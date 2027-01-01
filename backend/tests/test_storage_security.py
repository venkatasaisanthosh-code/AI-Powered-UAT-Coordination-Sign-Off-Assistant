import logging

import pytest

from app.core.storage import (
    BUCKET_DOCUMENTS,
    StorageError,
    StorageService,
    get_tenant_storage_path,
)


def test_storage_key_rejects_traversal_in_scope_ids():
    with pytest.raises(ValueError):
        get_tenant_storage_path("../other-tenant", "project", "resource", "file.pdf")


def test_remote_storage_failure_does_not_fall_back_to_local_or_log_body(
    monkeypatch, caplog
):
    class Response:
        status_code = 503
        text = "provider response includes sensitive details"

    class Client:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return None

        def post(self, *_args, **_kwargs):
            return Response()

    monkeypatch.setattr("app.core.storage.httpx.Client", lambda **_kwargs: Client())
    service = StorageService.__new__(StorageService)
    service.supabase_url = "https://storage.example.invalid"
    service.service_key = "test-only-storage-key"
    service._supabase_client = None

    with caplog.at_level(logging.WARNING):
        with pytest.raises(StorageError, match="HTTP 503"):
            service.upload_file(
                BUCKET_DOCUMENTS, "org/project/document/file.pdf", b"fixture"
            )

    assert "provider response includes sensitive details" not in caplog.text
