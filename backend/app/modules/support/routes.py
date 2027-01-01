import logging
import secrets
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlmodel import Session, select

from app.api.deps import get_current_active_superuser, get_db
from app.models import User
from app.modules.support.models import SupportInquiry

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/support", tags=["support"])


class InquiryCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    topic: str = Field(..., max_length=50)
    message: str = Field(..., min_length=10, max_length=2000)


class InquiryResponse(BaseModel):
    ticket_number: str
    status: str
    name: str
    topic: str
    created_at: str


class InquiryPrivateResponse(InquiryResponse):
    email: EmailStr
    message: str


@router.post("/inquiries", response_model=InquiryResponse)
def submit_support_inquiry(inquiry: InquiryCreate, session: Session = Depends(get_db)):
    ticket_number = (
        f"AIQ-{datetime.now(UTC).strftime('%Y%m')}-{secrets.randbelow(900000) + 100000}"
    )
    created_at = datetime.now(UTC)
    record = SupportInquiry(
        ticket_number=ticket_number,
        name=inquiry.name.strip(),
        email=str(inquiry.email).lower(),
        topic=inquiry.topic.strip(),
        message=inquiry.message.strip(),
        created_at=created_at,
    )
    session.add(record)
    session.commit()
    logger.info("Support inquiry received")
    return InquiryResponse(
        ticket_number=ticket_number,
        status="received",
        name=record.name,
        topic=record.topic,
        created_at=created_at.isoformat(),
    )


@router.get("/inquiries/{ticket_number}", response_model=InquiryPrivateResponse)
def get_support_inquiry(
    ticket_number: str,
    session: Session = Depends(get_db),
    _admin: User = Depends(get_current_active_superuser),
):
    inquiry = session.exec(
        select(SupportInquiry).where(SupportInquiry.ticket_number == ticket_number)
    ).first()
    if inquiry is None:
        raise HTTPException(404, "Inquiry not found")
    return InquiryPrivateResponse(
        ticket_number=inquiry.ticket_number,
        status=inquiry.status,
        name=inquiry.name,
        topic=inquiry.topic,
        created_at=inquiry.created_at.isoformat(),
        email=inquiry.email,
        message=inquiry.message,
    )
