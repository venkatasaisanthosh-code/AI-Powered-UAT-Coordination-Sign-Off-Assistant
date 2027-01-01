import logging
import mimetypes
import re
from pathlib import Path, PurePosixPath
from urllib.parse import quote

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)

BUCKET_DOCUMENTS = "acceptiq-documents"
BUCKET_EVIDENCE = "acceptiq-evidence"
BUCKET_REPORTS = "acceptiq-reports"
_SAFE_COMPONENT = re.compile(r"^[A-Za-z0-9_-]{1,100}$")
_ALLOWED_BUCKETS = {BUCKET_DOCUMENTS, BUCKET_EVIDENCE, BUCKET_REPORTS}


class StorageError(RuntimeError):
    """Raised when configured remote storage cannot safely complete an operation."""


def _validate_object_path(bucket: str, path: str) -> None:
    parts = PurePosixPath(path).parts
    if (
        bucket not in _ALLOWED_BUCKETS
        or not path
        or "\\" in path
        or "\x00" in path
        or path.startswith("/")
        or any(part in {"", ".", ".."} for part in parts)
    ):
        raise ValueError("Storage object path is invalid")


def get_tenant_storage_path(
    org_id: str,
    project_id: str,
    resource_id: str,
    filename: str,
) -> str:
    """Generate a clean tenant-isolated path: {org_id}/{project_id}/{resource_id}/{filename}"""
    components = (org_id, project_id, resource_id)
    if not all(_SAFE_COMPONENT.fullmatch(str(value)) for value in components):
        raise ValueError("Storage scope contains an invalid path component")
    safe_filename = PurePosixPath(str(filename).replace("\\", "/")).name.replace(
        " ", "_"
    )
    if not safe_filename or safe_filename in {".", ".."} or "\x00" in safe_filename:
        raise ValueError("Storage filename is invalid")
    return "/".join((*components, safe_filename))


class StorageService:
    def __init__(self):
        self.supabase_url = (
            settings.SUPABASE_URL.rstrip("/") if settings.SUPABASE_URL else None
        )
        self.service_key = (
            settings.SUPABASE_SERVICE_ROLE_KEY or settings.SUPABASE_SECRET_KEY
        )
        self._supabase_client = None
        if self.supabase_url and self.service_key:
            try:
                from supabase import create_client

                self._supabase_client = create_client(
                    self.supabase_url, self.service_key
                )
            except Exception as exc:
                logger.warning(
                    "Could not initialize Supabase SDK client (%s)", type(exc).__name__
                )

    @property
    def is_supabase_enabled(self) -> bool:
        return bool(self.supabase_url and self.service_key)

    def upload_file(
        self,
        bucket: str,
        path: str,
        content: bytes,
        content_type: str | None = None,
    ) -> str:
        """
        Uploads file content to Supabase Storage if configured,
        or stores locally on disk.
        Returns the persistent storage identifier/path.
        """
        if not content_type:
            content_type, _ = mimetypes.guess_type(path)
            if not content_type:
                content_type = "application/octet-stream"

        _validate_object_path(bucket, path)

        if self.supabase_url and not self.service_key:
            raise StorageError(
                "Remote storage is configured without a server credential"
            )

        if self.is_supabase_enabled:
            if self._supabase_client:
                try:
                    self._supabase_client.storage.from_(bucket).upload(
                        path=path,
                        file=content,
                        file_options={"content-type": content_type, "upsert": "true"},
                    )
                    logger.info("Uploaded to Supabase Storage via SDK (bucket=%s)", bucket)
                    return f"supabase://{bucket}/{path}"
                except Exception as exc:
                    logger.warning(
                        "Supabase SDK upload failed (%s); trying REST",
                        type(exc).__name__,
                    )

            url = f"{self.supabase_url}/storage/v1/object/{quote(bucket, safe='')}/{quote(path, safe='/')}"
            headers = {
                "apikey": self.service_key,
                "Authorization": f"Bearer {self.service_key}",
                "Content-Type": content_type,
                "x-upsert": "true",
            }
            try:
                with httpx.Client(timeout=30.0) as client:
                    resp = client.post(url, content=content, headers=headers)
                    if resp.status_code in (200, 201):
                        logger.info("Uploaded to Supabase Storage via REST (bucket=%s)", bucket)
                        return f"supabase://{bucket}/{path}"
                    else:
                        raise StorageError(
                            f"Remote storage upload returned HTTP {resp.status_code}"
                        )
            except StorageError:
                raise
            except Exception as exc:
                logger.error("Supabase Storage upload failed (%s)", type(exc).__name__)
                raise StorageError("Remote storage upload failed") from exc
            raise StorageError("Remote storage upload failed")

        # Local fallback
        local_dir = settings.storage_path / bucket
        local_path = local_dir / path
        local_path.parent.mkdir(parents=True, exist_ok=True)
        local_path.write_bytes(content)
        return str(local_path)

    def download_file(self, storage_path: str) -> tuple[bytes, str]:
        """
        Downloads file from Supabase Storage or local disk.
        Returns (content_bytes, content_type).
        """
        if storage_path.startswith("supabase://"):
            parts = storage_path.replace("supabase://", "", 1).split("/", 1)
            if len(parts) != 2 or not parts[0] or not parts[1]:
                raise StorageError("Remote storage identifier is malformed")
            bucket, obj_path = parts[0], parts[1]
            _validate_object_path(bucket, obj_path)
            if not self.is_supabase_enabled:
                raise StorageError("Remote storage is not configured")
            if self._supabase_client:
                try:
                    content = self._supabase_client.storage.from_(bucket).download(
                        obj_path
                    )
                    ct, _ = mimetypes.guess_type(obj_path)
                    return content, ct or "application/octet-stream"
                except Exception as exc:
                    logger.warning(
                        "Supabase SDK download failed (%s); trying REST",
                        type(exc).__name__,
                    )

            url = f"{self.supabase_url}/storage/v1/object/authenticated/{quote(bucket, safe='')}/{quote(obj_path, safe='/')}"
            headers = {
                "apikey": self.service_key,
                "Authorization": f"Bearer {self.service_key}",
            }
            try:
                with httpx.Client(timeout=30.0) as client:
                    resp = client.get(url, headers=headers)
                if resp.status_code == 200:
                    ct = resp.headers.get("Content-Type", "application/octet-stream")
                    return resp.content, ct
                raise StorageError(
                    f"Remote storage download returned HTTP {resp.status_code}"
                )
            except StorageError:
                raise
            except Exception as exc:
                logger.error(
                    "Supabase Storage download failed (%s)", type(exc).__name__
                )
                raise StorageError("Remote storage download failed") from exc

        # Check local filesystem
        p = Path(storage_path)
        if p.is_file():
            ct, _ = mimetypes.guess_type(str(p))
            return p.read_bytes(), ct or "application/octet-stream"

        raise FileNotFoundError(f"Storage object not found: {storage_path}")

    def create_signed_url(
        self, storage_path: str, expires_in: int = 3600
    ) -> str | None:
        """Generate a time-limited signed URL for authorized direct download."""
        if storage_path.startswith("supabase://") and self.is_supabase_enabled:
            parts = storage_path.replace("supabase://", "", 1).split("/", 1)
            if len(parts) != 2 or not parts[0] or not parts[1]:
                raise StorageError("Remote storage identifier is malformed")
            bucket, obj_path = parts[0], parts[1]
            _validate_object_path(bucket, obj_path)
            if self._supabase_client:
                try:
                    res = self._supabase_client.storage.from_(bucket).create_signed_url(
                        obj_path, expires_in
                    )
                    if isinstance(res, dict) and (
                        res.get("signedURL") or res.get("signedUrl")
                    ):
                        return res.get("signedURL") or res.get("signedUrl")
                except Exception as exc:
                    logger.warning(
                        "Supabase SDK signed URL request failed (%s)",
                        type(exc).__name__,
                    )

            url = f"{self.supabase_url}/storage/v1/object/sign/{quote(bucket, safe='')}/{quote(obj_path, safe='/')}"
            headers = {
                "apikey": self.service_key,
                "Authorization": f"Bearer {self.service_key}",
                "Content-Type": "application/json",
            }
            try:
                with httpx.Client(timeout=10.0) as client:
                    resp = client.post(
                        url, json={"expiresIn": expires_in}, headers=headers
                    )
                    if resp.status_code == 200:
                        signed_relative = resp.json().get("signedURL")
                        if signed_relative:
                            return f"{self.supabase_url}/storage/v1{signed_relative}"
            except Exception as exc:
                logger.warning("Failed to generate signed URL (%s)", type(exc).__name__)
        return None

    def delete_file(self, storage_path: str) -> bool:
        """Deletes file from Supabase Storage or local disk."""
        if storage_path.startswith("supabase://") and self.is_supabase_enabled:
            parts = storage_path.replace("supabase://", "", 1).split("/", 1)
            if len(parts) != 2 or not parts[0] or not parts[1]:
                raise StorageError("Remote storage identifier is malformed")
            bucket, obj_path = parts[0], parts[1]
            _validate_object_path(bucket, obj_path)
            if self._supabase_client:
                try:
                    self._supabase_client.storage.from_(bucket).remove([obj_path])
                    return True
                except Exception as exc:
                    logger.warning(
                        "Supabase SDK object removal failed (%s)", type(exc).__name__
                    )

            url = f"{self.supabase_url}/storage/v1/object/{quote(bucket, safe='')}/{quote(obj_path, safe='/')}"
            headers = {
                "apikey": self.service_key,
                "Authorization": f"Bearer {self.service_key}",
            }
            try:
                with httpx.Client(timeout=10.0) as client:
                    resp = client.delete(url, headers=headers)
                    return resp.status_code in (200, 204)
            except Exception as exc:
                logger.warning(
                    "Failed to delete storage object (%s)", type(exc).__name__
                )
                return False

        p = Path(storage_path)
        if p.is_file():
            p.unlink(missing_ok=True)
            return True
        return False


storage = StorageService()
