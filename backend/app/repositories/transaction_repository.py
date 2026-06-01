import uuid
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload
from app.models.category import Category
from app.models.transaction import Transaction
from app.repositories.base_repository import BaseRepository


def _load_options():
    return (
        joinedload(Transaction.category).selectinload(Category.children),
        selectinload(Transaction.transfer_peer),
    )


class TransactionRepository(BaseRepository[Transaction]):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, entity_id: uuid.UUID) -> Transaction | None:
        result = await self._session.execute(
            select(Transaction)
            .options(*_load_options())
            .where(Transaction.id == entity_id)
        )
        return result.unique().scalar_one_or_none()

    async def get_all(self) -> list[Transaction]:
        result = await self._session.execute(
            select(Transaction).options(*_load_options())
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
        await self._session.commit()
        return await self.get_by_id(entity_id)

    async def delete_by_id(self, entity_id: uuid.UUID) -> None:
        transaction = await self._session.get(Transaction, entity_id)
        if transaction is not None:
            await self._session.delete(transaction)
            await self._session.commit()

    async def create_transfer_pair(
        self,
        source_account_id: uuid.UUID,
        dest_account_id: uuid.UUID,
        amount,
        tx_date,
        note: str | None,
    ) -> Transaction:
        from app.models.transaction import TransactionType
        expense_leg = Transaction(
            account_id=source_account_id,
            type=TransactionType.expense.value,
            amount=amount,
            date=tx_date,
            note=note,
            category_id=None,
        )
        income_leg = Transaction(
            account_id=dest_account_id,
            type=TransactionType.income.value,
            amount=amount,
            date=tx_date,
            note=note,
            category_id=None,
        )
        self._session.add_all([expense_leg, income_leg])
        await self._session.flush()
        expense_leg.transfer_peer_id = income_leg.id
        income_leg.transfer_peer_id = expense_leg.id
        await self._session.commit()
        result = await self.get_by_id(expense_leg.id)
        return result  # type: ignore[return-value]

    async def update_transfer_pair(
        self,
        leg_id: uuid.UUID,
        peer_id: uuid.UUID,
        update_data: dict,
    ) -> Transaction:
        for entity_id in (leg_id, peer_id):
            row = await self._session.get(Transaction, entity_id)
            if row is not None:
                for k, v in update_data.items():
                    setattr(row, k, v)
        await self._session.commit()
        result = await self.get_by_id(leg_id)
        return result  # type: ignore[return-value]

    async def delete_transfer_pair(self, leg_id: uuid.UUID, peer_id: uuid.UUID) -> None:
        for entity_id in (leg_id, peer_id):
            row = await self._session.get(Transaction, entity_id)
            if row is not None:
                await self._session.delete(row)
        await self._session.commit()

    async def get_by_account(
        self, account_id: uuid.UUID, limit: int = 100, offset: int = 0
    ) -> tuple[int, list[Transaction]]:
        count_stmt = select(func.count()).where(Transaction.account_id == account_id)
        count_result = await self._session.execute(count_stmt)
        total = count_result.scalar_one()

        stmt = (
            select(Transaction)
            .options(*_load_options())
            .where(Transaction.account_id == account_id)
            .order_by(Transaction.date.desc(), Transaction.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self._session.execute(stmt)
        items = list(result.unique().scalars().all())
        return total, items
