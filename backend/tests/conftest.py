import os
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
import secrets
import uuid

import pytest
from dotenv import dotenv_values
from sqlalchemy.dialects.sqlite.base import SQLiteCompiler

# Enable SQLite to safely ignore FOR UPDATE row locks in test isolation
SQLiteCompiler.for_update = lambda self, select, **kw: ""

# Always point this suite at its dedicated database before importing the application.
config = dotenv_values(Path(__file__).resolve().parents[2] / ".env")
prod_config = dotenv_values(Path(__file__).resolve().parents[2] / ".env.production")
db_user = os.environ.get("POSTGRES_USER") or config.get("POSTGRES_USER") or "acceptiq"
db_pass = os.environ.get("POSTGRES_PASSWORD") or config.get("POSTGRES_PASSWORD") or ""
db_host = os.environ.get("POSTGRES_HOST") or config.get("POSTGRES_HOST") or "127.0.0.1"
db_port = os.environ.get("POSTGRES_PORT") or config.get("POSTGRES_PORT") or "55432"
default_db_url = f"postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/acceptiq" if db_pass else f"postgresql://{db_user}@{db_host}:{db_port}/acceptiq"
raw_url = os.environ.get("DATABASE_URL") or prod_config.get("MIGRATION_DATABASE_URL") or prod_config.get("DATABASE_URL") or config.get("DATABASE_URL") or default_db_url
test_db_url = os.environ.get("TEST_DATABASE_URL") or "sqlite:///./acceptiq_test.db"
os.environ["DATABASE_URL"] = test_db_url
os.environ["RUNTIME_DATABASE_URL"] = test_db_url
os.environ["MIGRATION_DATABASE_URL"] = test_db_url
os.environ["FASTAPI_ENV"] = "development"
os.environ.setdefault("SECRET_KEY", config.get("SECRET_KEY") or secrets.token_hex(32))
os.environ.setdefault("PROJECT_NAME", config.get("PROJECT_NAME") or "AcceptIQ")
os.environ.setdefault("FIRST_SUPERUSER", config.get("FIRST_SUPERUSER") or "admin@acceptiq.internal")
os.environ.setdefault("FIRST_SUPERUSER_PASSWORD", config.get("FIRST_SUPERUSER_PASSWORD") or secrets.token_urlsafe(24))
os.environ["SMTP_HOST"] = os.environ.get("SMTP_HOST") or config.get("SMTP_HOST") or "127.0.0.1"
os.environ["SMTP_PORT"] = os.environ.get("SMTP_PORT") or config.get("SMTP_PORT") or "1025"
os.environ["SMTP_TLS"] = os.environ.get("SMTP_TLS") or config.get("SMTP_TLS") or "false"

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlmodel import Session, SQLModel
from app.main import app
from app.core.db import engine
from app.core.security import get_password_hash
from app.models import User
from app.modules.organizations.models import Organization, Membership, Project, ProjectRole
from app.modules.organizations.service import _IN_MEMORY_RATE_BUCKETS
import app.modules.organizations.service as org_service
from tests.mock_mailpit import start_mock_mailpit, clear_messages


@pytest.fixture(scope="session", autouse=True)
def mailpit_service():
    smtp_srv, http_srv = start_mock_mailpit()
    yield
    if smtp_srv:
        try:
            smtp_srv.shutdown()
        except Exception:
            pass
    if http_srv:
        try:
            http_srv.shutdown()
        except Exception:
            pass


@pytest.fixture(scope="session", autouse=True)
def migrated():
    # Strict safety guard: never run tests against production Supabase database
    db_url = str(engine.url)
    assert "supabase" not in db_url.lower(), "FATAL: Test suite attempted to run against production Supabase database!"
    if "sqlite" in db_url:
        SQLModel.metadata.create_all(engine)
    else:
        assert engine.url.database == "acceptiq_test"
        ini_path = Path(__file__).resolve().parents[1] / "alembic.ini"
        config = Config(str(ini_path))
        config.set_main_option("script_location", str(Path(__file__).resolve().parents[1] / "app" / "alembic"))
        command.upgrade(config, "head")


@pytest.fixture(autouse=True)
def clean_database(migrated):
    db_url = str(engine.url)
    assert "supabase" not in db_url.lower(), "FATAL: Test suite attempted to touch production database!"
    _IN_MEMORY_RATE_BUCKETS.clear()
    org_service._DB_CONNECT_FAILED_UNTIL = 0.0
    clear_messages()
    with engine.begin() as connection:
        if "sqlite" in db_url:
            for table in reversed(SQLModel.metadata.sorted_tables):
                connection.execute(table.delete())
        else:
            assert engine.url.database == "acceptiq_test"
            names = ",".join('"' + t.name + '"' for t in SQLModel.metadata.sorted_tables)
            connection.execute(text(f"TRUNCATE {names} CASCADE"))


@pytest.fixture
def client():
    with TestClient(app) as value:
        yield value


@pytest.fixture
def identities():
    password = secrets.token_urlsafe(24)
    with Session(engine) as db:
        org = Organization(name="Synthetic Acme")
        other = Organization(name="Synthetic Other")
        db.add_all([org, other])
        db.flush()
        project = Project(name="Checkout", key="SHOP", organization_id=org.id)
        private = Project(name="Private", key="OTHER", organization_id=other.id)
        hidden = Project(name="Restricted", key="HIDDEN", organization_id=org.id)
        db.add_all([project, private, hidden])
        db.flush()
        result = {"org": str(org.id), "other_org": str(other.id), "project": str(project.id), "private": str(private.id), "hidden": str(hidden.id), "password": password}
        for name, role in [("admin", "pm"), ("tester", "tester"), ("owner", "owner"), ("observer", "observer")]:
            user = User(email=f"{name}-{uuid.uuid4().hex[:10]}@example.com", hashed_password=get_password_hash(password), full_name=name)
            db.add(user)
            db.flush()
            db.add(Membership(organization_id=org.id, user_id=user.id, is_admin=name == "admin"))
            db.add(ProjectRole(project_id=project.id, user_id=user.id, role=role))
            result[name] = {"id": str(user.id), "email": user.email}
        db.commit()
        return result


def sign_in(client, identities, name="admin"):
    response = client.post("/api/v1/auth/login", json={"email": identities[name]["email"], "password": identities["password"]})
    assert response.status_code == 200, response.text
    client.headers["x-csrf-token"] = client.cookies.get("acceptiq_csrf")
    return response
