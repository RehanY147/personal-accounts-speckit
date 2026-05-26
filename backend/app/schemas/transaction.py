from datetime import date, datetime
from decimal import Decimal
from typing import Optional
import uuid
from pydantic import BaseModel, Field, field_validator
from app.schemas.category import CategoryRead


class TransactionCreate(BaseModel):
    type: str = Field(..., pattern="^(income|expense)$")
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    date: date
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
    date: Optional[date] = None
    category_id: Optional[uuid.UUID] = None
    note: Optional[str] = Field(None, max_length=500)


class TransactionRead(BaseModel):
    id: uuid.UUID
    account_id: uuid.UUID
    type: str
    amount: Decimal
    date: date
    note: Optional[str]
    category: CategoryRead
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PaginatedTransactions(BaseModel):
    total: int
    items: list[TransactionRead]
