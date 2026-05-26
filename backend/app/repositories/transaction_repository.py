import uuid
from datetime import datetime, timezone
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload
from app.models.category import Category
from app.models.transaction import Transaction
from app.repositories.base_repository import BaseRepository


def _category_options():
    return joinedload(Transaction.category).selectinload(Category.children)


class TransactionRepository(BaseRepository[Transaction]):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, entity_id: uuid.UUID) -> Transaction | None:
        result = await self._session.execute(
            select(Transaction)
            .options(_category_options())
            .where(Transaction.id == entity_id)
        )
        return result.unique().scalar_one_or_none()

    async def get_all(self) -> list[Transaction]:
        result = await self._session.execute(
            select(Transaction).options(_category_options())
        )
        return list(result.unique().scalars().all())

    async def create(self, data: dict) -> Transaction:
        transaction = Transaction(**data)
        self._session.add(transaction)
        await self._session.commit()
        return await self.get_by_id(transaction.id)  # type: ignore[return-value]

    async def update(self, entity_id: uuid.UUID, data: dict) -> Transaction | None:
        transaction = await self.get_by_id(entity_id)
        if transaction is None:
            return None
        for key, value in data.items():
            setattr(transaction, key, value)
        transaction.updated_at = datetime.now(timezone.utc)
        await self._session.commit()
        return await self.get_by_id(entity_id)

    async def get_by_account(
        self, account_id: uuid.UUID, limit: int = 100, offset: int = 0
    ) -> tuple[int, list[Transaction]]:
        count_stmt = select(func.count()).where(Transaction.account_id == account_id)
        count_result = await self._session.execute(count_stmt)
        total = count_result.scalar_one()

        stmt = (
            select(Transaction)
            .options(_category_options())
            .where(Transaction.account_id == account_id)
            .order_by(Transaction.date.desc(), Transaction.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self._session.execute(stmt)
        items = list(result.unique().scalars().all())
        return total, items
