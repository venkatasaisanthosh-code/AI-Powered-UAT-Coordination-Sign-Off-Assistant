import os
import sys
import zipfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
OUTPUT_ZIP = ROOT_DIR / "acceptiq-v2.0.0-release.zip"

EXCLUDE_DIRS = {
    ".git",
    ".venv",
    "node_modules",
    ".research",
    ".local",
    "scratch",
    "__pycache__",
    ".pytest_cache",
    ".gemini",
    ".system_generated",
    ".agent",
    "dist",
    "build",
    "playwright-report",
    "test-results"
}

EXCLUDE_FILES = {
    ".env",
    ".env.production",
    ".env.local",
    "customer_credentials.json",
    "secret_rotation_meta.json",
    "acceptiq-v2.0.0-release.zip",
    "test_demo.db",
    "shopflow.db"
}

EXCLUDE_EXTENSIONS = {
    ".pyc",
    ".pyo",
    ".log"
}

def is_excluded(path: Path) -> bool:
    for part in path.parts:
        if part in EXCLUDE_DIRS:
            return True
    if path.name in EXCLUDE_FILES:
        return True
    if path.suffix in EXCLUDE_EXTENSIONS:
        return True
    # Exclude any scratch credentials or temporary dumps
    if "scratch" in path.parts and ("credential" in path.name.lower() or "password" in path.name.lower()):
        return True
    return False

def create_release_zip():
    print(f"Creating sanitized release package at: {OUTPUT_ZIP.name}")
    count = 0
    with zipfile.ZipFile(OUTPUT_ZIP, "w", zipfile.ZIP_DEFLATED) as zipf:
        for file_path in ROOT_DIR.rglob("*"):
            if file_path.is_file():
                rel_path = file_path.relative_to(ROOT_DIR)
                if not is_excluded(rel_path):
                    zipf.write(file_path, arcname=str(rel_path))
                    count += 1
    size_mb = OUTPUT_ZIP.stat().st_size / (1024 * 1024)
    print(f"Successfully packaged {count} files into {OUTPUT_ZIP.name} ({size_mb:.2f} MB)")

if __name__ == "__main__":
    create_release_zip()
