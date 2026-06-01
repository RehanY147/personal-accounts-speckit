from datetime import date as Date, datetime
from decimal import Decimal
from typing import Optional
import uuid
from pydantic import BaseModel, Field, field_validator


class LoanCreate(BaseModel):
    borrower_name: str = Field(..., min_length=1, max_length=255)
    account_id: uuid.UUID
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    date: Date
    note: Optional[str] = Field(None, max_length=500)

    @field_validator("amount")
    @classmethod
    def amount_must_be_positive(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("amount must be greater than 0")
        return v


class LoanDisbursementCreate(BaseModel):
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    date: Date
    note: Optional[str] = Field(None, max_length=500)

    @field_validator("amount")
    @classmethod
    def amount_must_be_positive(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("amount must be greater than 0")
        return v


class LoanRepaymentCreate(BaseModel):
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    date: Date
    note: Optional[str] = Field(None, max_length=500)

    @field_validator("amount")
    @classmethod
    def amount_must_be_positive(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("amount must be greater than 0")
        return v


class LoanTransactionRead(BaseModel):
    id: uuid.UUID
    account_id: uuid.UUID
    type: str
    amount: Decimal
    date: Date
    note: Optional[str]
    loan_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class LoanRead(BaseModel):
    id: uuid.UUID
    borrower_name: str
    account_id: uuid.UUID
    account_name: str
    note: Optional[str]
    outstanding_balance: Decimal
    transaction_count: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class LoanDetailRead(LoanRead):
    transactions: list[LoanTransactionRead]
