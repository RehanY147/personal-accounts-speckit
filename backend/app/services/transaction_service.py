import uuid
from typing import TYPE_CHECKING
from fastapi import HTTPException, status
from app.repositories.account_repository import AccountRepository
from app.repositories.category_repository import CategoryRepository
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.transaction import (
    PaginatedTransactions,
    TransactionCreate,
    TransactionRead,
    TransactionUpdate,
    TransferUpdate,
)

if TYPE_CHECKING:
    from app.services.transfer_service import TransferService


class TransactionService:
    def __init__(
        self,
        transaction_repository: TransactionRepository,
        account_repository: AccountRepository,
        category_repository: CategoryRepository,
        transfer_service: "TransferService | None" = None,
    ) -> None:
        self._transactions = transaction_repository
        self._accounts = account_repository
        self._categories = category_repository
        self._transfers = transfer_service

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

        if transaction.transfer_peer_id is not None and self._transfers is not None:
            transfer_update = TransferUpdate(
                amount=data.amount,
                date=data.date,
                note=data.note,
            )
            return await self._transfers.update_transfer(account_id, transaction_id, transfer_update)

        update_data = {k: v for k, v in data.model_dump().items() if v is not None}

        if transaction.loan_id is not None:
            update_data.pop("type", None)
            update_data.pop("category_id", None)
        elif "category_id" in update_data:
            category = await self._categories.get_by_id(data.category_id)
            if category is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")

        updated = await self._transactions.update(transaction_id, update_data)
        return TransactionRead.model_validate(updated)

    async def delete_transaction(self, account_id: uuid.UUID, transaction_id: uuid.UUID) -> None:
        transaction = await self._transactions.get_by_id(transaction_id)
        if transaction is None or transaction.account_id != account_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")

        if transaction.transfer_peer_id is not None and self._transfers is not None:
            await self._transfers.delete_transfer(account_id, transaction_id)
        else:
            await self._transactions.delete_by_id(transaction_id)
