from __future__ import annotations
from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import DECIMAL, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
import uuid


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    initial_balance: Mapped[Decimal] = mapped_column(DECIMAL(15, 2), nullable=False, default=Decimal("0.00"))
    created_at: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())

    transactions: Mapped[list["Transaction"]] = relationship("Transaction", back_populates="account", lazy="select")
