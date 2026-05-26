from datetime import datetime
from decimal import Decimal
import uuid
from pydantic import BaseModel, Field


class AccountCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    initial_balance: Decimal = Field(default=Decimal("0.00"), decimal_places=2)


class AccountRead(BaseModel):
    id: uuid.UUID
    name: str
    initial_balance: Decimal
    current_balance: Decimal
    created_at: datetime

    model_config = {"from_attributes": True}
