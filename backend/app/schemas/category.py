from __future__ import annotations
from typing import Optional
import uuid
from pydantic import BaseModel


class CategoryRead(BaseModel):
    id: uuid.UUID
    name: str
    color: Optional[str]
    parent_id: Optional[uuid.UUID]
    sort_order: int
    children: list[CategoryRead] = []

    model_config = {"from_attributes": True}


CategoryRead.model_rebuild()
