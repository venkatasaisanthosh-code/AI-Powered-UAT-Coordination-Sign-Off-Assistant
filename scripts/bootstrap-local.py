"""Create development-only secrets without printing them or overwriting existing files."""
from pathlib import Path
import secrets

root = Path(__file__).resolve().parents[1]
local = root / ".local"
local.mkdir(exist_ok=True)
services = local / "services.env"
if not services.exists():
    services.write_text(f"POSTGRES_PASSWORD={secrets.token_urlsafe(32)}\n", encoding="utf-8")
password = services.read_text(encoding="utf-8").strip().split("=", 1)[1]
env = root / ".env"
if not env.exists():
    env.write_text(
        f"PROJECT_NAME=AcceptIQ\nSECRET_KEY={secrets.token_urlsafe(48)}\n"
        f"FIRST_SUPERUSER=admin@example.com\nFIRST_SUPERUSER_PASSWORD={secrets.token_urlsafe(24)}\n"
        f"DATABASE_URL=postgresql://acceptiq:{password}@127.0.0.1:55432/acceptiq\n"
        "FRONTEND_HOST=http://localhost:5173\nFASTAPI_ENV=development\n"
        "SMTP_HOST=127.0.0.1\nSMTP_PORT=1025\nSMTP_TLS=false\n"
        "EMAILS_FROM_EMAIL=noreply@example.com\n",
        encoding="utf-8",
    )
baseline = root / ".research" / "fastapi" / ".env"
if baseline.parent.exists() and not (local / "baseline-configured").exists():
    # Upstream .env is example configuration, not user data. Preserve before replacing.
    if baseline.exists():
        (local / "upstream.env.example").write_bytes(baseline.read_bytes())
    baseline.write_text(env.read_text(encoding="utf-8").replace("/acceptiq\n", "/acceptiq_baseline\n"), encoding="utf-8")
    (local / "baseline-configured").touch()
print("Development configuration is in ignored .env and .local/services.env; secrets not displayed.")
