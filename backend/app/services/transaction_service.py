import uuid
from fastapi import HTTPException, status
from app.repositories.account_repository import AccountRepository
from app.repositories.category_repository import CategoryRepository
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.transaction import (
    PaginatedTransactions,
    TransactionCreate,
    TransactionRead,
    TransactionUpdate,
)


class TransactionService:
    def __init__(
        self,
        transaction_repository: TransactionRepository,
        account_repository: AccountRepository,
        category_repository: CategoryRepository,
    ) -> None:
        self._transactions = transaction_repository
        self._accounts = account_repository
        self._categories = category_repository

    async def list_transactions(
        self, account_id: uuid.UUID, limit: int = 100, offset: int = 0
    ) -> PaginatedTransactions:
        account = await self._accounts.get_by_id(account_id)
        if account is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
        total, items = await self._transactions.get_by_account(account_id, limit, offset)
        return PaginatedTransactions(total=total, items=[TransactionRead.model_validate(t) for t in items])

    async def create_transaction(self, account_id: uuid.UUID, data: TransactionCreate) -> TransactionRead:
        account = await self._accounts.get_by_id(account_id)
        if account is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
        category = await self._categories.get_by_id(data.category_id)
        if category is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        payload = data.model_dump()
        payload["account_id"] = account_id
        transaction = await self._transactions.create(payload)
        return TransactionRead.model_validate(transaction)

    async def update_transaction(
        self, account_id: uuid.UUID, transaction_id: uuid.UUID, data: TransactionUpdate
    ) -> TransactionRead:
        account = await self._accounts.get_by_id(account_id)
        if account is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
        transaction = await self._transactions.get_by_id(transaction_id)
        if transaction is None or transaction.account_id != account_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
        if data.category_id is not None:
            category = await self._categories.get_by_id(data.category_id)
            if category is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        update_data = {k: v for k, v in data.model_dump().items() if v is not None}
        updated = await self._transactions.update(transaction_id, update_data)
        return TransactionRead.model_validate(updated)
