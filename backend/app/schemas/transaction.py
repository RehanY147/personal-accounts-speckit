from datetime import date as Date, datetime
from decimal import Decimal
from typing import Optional
import uuid
from pydantic import BaseModel, Field, field_validator, model_validator
from app.schemas.category import CategoryRead


class TransactionCreate(BaseModel):
    type: str = Field(..., pattern="^(income|expense)$")
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    date: Date
    category_id: uuid.UUID
    note: Optional[str] = Field(None, max_length=500)

    @field_validator("amount")
    @classmethod
    def amount_must_be_positive(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("amount must be greater than 0")
        return v


class TransactionUpdate(BaseModel):
    type: Optional[str] = Field(None, pattern="^(income|expense)$")
    amount: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    date: Optional[Date] = None
    category_id: Optional[uuid.UUID] = None
    note: Optional[str] = Field(None, max_length=500)


class TransactionRead(BaseModel):
    id: uuid.UUID
    account_id: uuid.UUID
    type: str
    amount: Decimal
    date: Date
    note: Optional[str]
    category: Optional[CategoryRead]
    transfer_peer_id: Optional[uuid.UUID] = None
    transfer_peer_account_id: Optional[uuid.UUID] = None
    loan_id: Optional[uuid.UUID] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

    @model_validator(mode="before")
    @classmethod
    def extract_from_orm(cls, data: object) -> object:
        if isinstance(data, dict):
            return data
        peer = getattr(data, "transfer_peer", None)
        return {
            "id": data.id,  # type: ignore[union-attr]
            "account_id": data.account_id,  # type: ignore[union-attr]
            "type": data.type,  # type: ignore[union-attr]
            "amount": data.amount,  # type: ignore[union-attr]
            "date": data.date,  # type: ignore[union-attr]
            "note": data.note,  # type: ignore[union-attr]
            "category": data.category,  # type: ignore[union-attr]
            "transfer_peer_id": data.transfer_peer_id,  # type: ignore[union-attr]
            "transfer_peer_account_id": peer.account_id if peer is not None else None,
            "loan_id": data.loan_id,  # type: ignore[union-attr]
            "created_at": data.created_at,  # type: ignore[union-attr]
            "updated_at": data.updated_at,  # type: ignore[union-attr]
        }


class PaginatedTransactions(BaseModel):
    total: int
    items: list[TransactionRead]


class TransferCreate(BaseModel):
    destination_account_id: uuid.UUID
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    date: Date
    note: Optional[str] = Field(None, max_length=500)

    @field_validator("amount")
    @classmethod
    def amount_must_be_positive(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("amount must be greater than 0")
        return v


class TransferUpdate(BaseModel):
    amount: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    date: Optional[Date] = None
    note: Optional[str] = Field(None, max_length=500)
