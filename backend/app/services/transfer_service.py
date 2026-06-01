import uuid
from fastapi import HTTPException, status
from app.repositories.account_repository import AccountRepository
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.transaction import TransactionRead, TransferCreate, TransferUpdate


class TransferService:
    def __init__(
        self,
        transaction_repository: TransactionRepository,
        account_repository: AccountRepository,
    ) -> None:
        self._transactions = transaction_repository
        self._accounts = account_repository

    async def create_transfer(self, source_account_id: uuid.UUID, data: TransferCreate) -> TransactionRead:
        source = await self._accounts.get_by_id(source_account_id)
        if source is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source account not found")

        if data.destination_account_id == source_account_id:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Source and destination account must differ",
            )

        destination = await self._accounts.get_by_id(data.destination_account_id)
        if destination is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Destination account not found")

        expense_leg = await self._transactions.create_transfer_pair(
            source_account_id=source_account_id,
            dest_account_id=data.destination_account_id,
            amount=data.amount,
            tx_date=data.date,
            note=data.note,
        )
        return TransactionRead.model_validate(expense_leg)

    async def update_transfer(
        self,
        account_id: uuid.UUID,
        transaction_id: uuid.UUID,
        data: TransferUpdate,
    ) -> TransactionRead:
        transaction = await self._transactions.get_by_id(transaction_id)
        if transaction is None or transaction.account_id != account_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
        if transaction.transfer_peer_id is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction is not a transfer")

        update_data = {k: v for k, v in data.model_dump().items() if v is not None}
        updated = await self._transactions.update_transfer_pair(
            transaction_id, transaction.transfer_peer_id, update_data
        )
        return TransactionRead.model_validate(updated)

    async def delete_transfer(self, account_id: uuid.UUID, transaction_id: uuid.UUID) -> None:
        transaction = await self._transactions.get_by_id(transaction_id)
        if transaction is None or transaction.account_id != account_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
        if transaction.transfer_peer_id is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction is not a transfer")

        await self._transactions.delete_transfer_pair(transaction_id, transaction.transfer_peer_id)
