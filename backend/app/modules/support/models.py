import uuid
from datetime import UTC, datetime

from sqlalchemy import Column, DateTime, Text, UniqueConstraint
from sqlmodel import Field, SQLModel


def utc_now() -> datetime:
    return datetime.now(UTC)


class SupportInquiry(SQLModel, table=True):
    __table_args__ = (
        UniqueConstraint("ticket_number", name="uq_supportinquiry_ticket_number"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    ticket_number: str = Field(max_length=32, nullable=False)
    name: str = Field(max_length=100, nullable=False)
    email: str = Field(max_length=254, nullable=False)
    topic: str = Field(max_length=50, nullable=False)
    message: str = Field(sa_column=Column(Text, nullable=False))
    status: str = Field(default="new", max_length=32, nullable=False)
    created_at: datetime = Field(
        default_factory=utc_now, sa_type=DateTime(timezone=True)
    )
