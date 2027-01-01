"""One-time, non-overwriting adoption from the audited local upstream revision."""
from pathlib import Path
import shutil
import subprocess

root = Path(__file__).resolve().parents[1]
upstream = root / ".research" / "fastapi"
expected = "77e550a73bb49dd2967622c5ed11bf7a49603c93"
assert subprocess.check_output(["git", "-C", str(upstream), "rev-parse", "HEAD"], text=True).strip() == expected
paths = subprocess.check_output(["git", "-C", str(upstream), "ls-files"], text=True).splitlines()
selected = [p for p in paths if p.startswith(("backend/", "frontend/", "packages/emails/")) or p in {"pyproject.toml", "uv.lock", "package.json", "bun.lock", ".python-version"}]
for name in selected:
    if (root / name).exists():
        raise SystemExit(f"Refusing to overwrite {name}")
for name in selected:
    destination = root / name
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(upstream / name, destination)
print(f"Adopted {len(selected)} tracked files from {expected}; upstream license retained in docs/licenses.")
