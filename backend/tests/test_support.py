from sqlmodel import Session, select

from app.core.db import engine
from app.modules.support.models import SupportInquiry


def test_public_inquiry_is_persisted_without_returning_message_or_email(client):
    response = client.post(
        "/api/v1/support/inquiries",
        json={
            "name": "Portfolio Reviewer",
            "email": "reviewer@example.com",
            "topic": "product",
            "message": "Please share the product overview.",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["ticket_number"].startswith("AIQ-")
    assert "email" not in payload
    assert "message" not in payload
    with Session(engine) as session:
        stored = session.exec(
            select(SupportInquiry).where(
                SupportInquiry.ticket_number == payload["ticket_number"]
            )
        ).one()
        assert stored.email == "reviewer@example.com"
        assert stored.message == "Please share the product overview."


def test_support_inquiry_details_require_superuser(client):
    response = client.get("/api/v1/support/inquiries/AIQ-202701-123456")
    assert response.status_code in (401, 403)


def test_support_inquiry_rejects_invalid_email(client):
    response = client.post(
        "/api/v1/support/inquiries",
        json={
            "name": "Portfolio Reviewer",
            "email": "not-an-email",
            "topic": "product",
            "message": "Please share the product overview.",
        },
    )
    assert response.status_code == 422
