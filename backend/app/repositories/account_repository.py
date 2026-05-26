import uuid
from decimal import Decimal
from sqlalchemy import case, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.account import Account
from app.models.transaction import Transaction, TransactionType
from app.repositories.base_repository import BaseRepository
from app.schemas.account import AccountRead


class AccountRepository(BaseRepository[Account]):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, entity_id: uuid.UUID) -> Account | None:
        result = await self._session.execute(select(Account).where(Account.id == entity_id))
        return result.scalar_one_or_none()

    async def get_all(self) -> list[Account]:
        result = await self._session.execute(select(Account).order_by(Account.created_at))
        return list(result.scalars().all())

    async def create(self, data: dict) -> Account:
        account = Account(**data)
        self._session.add(account)
        await self._session.commit()
        await self._session.refresh(account)
        return account

    async def update(self, entity_id: uuid.UUID, data: dict) -> Account | None:
        account = await self.get_by_id(entity_id)
        if account is None:
            return None
        for key, value in data.items():
            setattr(account, key, value)
        await self._session.commit()
        await self._session.refresh(account)
        return account

    async def get_all_with_balance(self) -> list[AccountRead]:
        income_sum = func.coalesce(
            func.sum(
                case((Transaction.type == TransactionType.income, Transaction.amount), else_=Decimal("0.00"))
            ),
            Decimal("0.00"),
        )
        expense_sum = func.coalesce(
            func.sum(
                case((Transaction.type == TransactionType.expense, Transaction.amount), else_=Decimal("0.00"))
            ),
            Decimal("0.00"),
        )
        stmt = (
            select(
                Account,
                (Account.initial_balance + income_sum - expense_sum).label("current_balance"),
            )
            .outerjoin(Transaction, Transaction.account_id == Account.id)
            .group_by(Account.id)
            .order_by(Account.created_at)
        )
        result = await self._session.execute(stmt)
        rows = result.all()
        return [
            AccountRead(
                id=row.Account.id,
                name=row.Account.name,
                initial_balance=row.Account.initial_balance,
                current_balance=row.current_balance,
                created_at=row.Account.created_at,
            )
            for row in rows
        ]

    async def get_with_balance(self, account_id: uuid.UUID) -> AccountRead | None:
        income_sum = func.coalesce(
            func.sum(
                case((Transaction.type == TransactionType.income, Transaction.amount), else_=Decimal("0.00"))
            ),
            Decimal("0.00"),
        )
        expense_sum = func.coalesce(
            func.sum(
                case((Transaction.type == TransactionType.expense, Transaction.amount), else_=Decimal("0.00"))
            ),
            Decimal("0.00"),
        )
        stmt = (
            select(
                Account,
                (Account.initial_balance + income_sum - expense_sum).label("current_balance"),
            )
            .outerjoin(Transaction, Transaction.account_id == Account.id)
            .where(Account.id == account_id)
            .group_by(Account.id)
        )
        result = await self._session.execute(stmt)
        row = result.one_or_none()
        if row is None:
            return None
        return AccountRead(
            id=row.Account.id,
            name=row.Account.name,
            initial_balance=row.Account.initial_balance,
            current_balance=row.current_balance,
            created_at=row.Account.created_at,
        )
