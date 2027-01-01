"""Archive only the newly adopted, obsolete starter flows; retain reusable primitives."""
from pathlib import Path
import shutil

root = Path(__file__).resolve().parents[1]
for relative, name in [("backend/tests", "inherited-backend-tests"), ("frontend/src", "inherited-frontend-src"), ("frontend/tests", "inherited-frontend-tests")]:
    source = (root / relative).resolve()
    destination = (root / ".research" / name).resolve()
    assert source.is_relative_to(root) and destination.is_relative_to(root / ".research")
    if destination.exists():
        raise SystemExit(f"Archive already exists: {destination.name}")
    shutil.move(source, destination)
    source.mkdir(parents=True)
original = root / ".research/inherited-frontend-src"
for relative in ["components/ui", "lib/utils.ts", "components/theme-provider.tsx", "vite-env.d.ts"]:
    source = original / relative
    if not source.exists():
        continue
    destination = root / "frontend/src" / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    if source.is_dir():
        shutil.copytree(source, destination)
    else:
        shutil.copy2(source, destination)
print("Archived inherited product flows; retained shadcn UI, theme provider, and utilities.")
