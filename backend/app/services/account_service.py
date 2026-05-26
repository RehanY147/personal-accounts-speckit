import uuid
from fastapi import HTTPException, status
from app.repositories.account_repository import AccountRepository
from app.schemas.account import AccountCreate, AccountRead


class AccountService:
    def __init__(self, repository: AccountRepository) -> None:
        self._repository = repository

    async def list_accounts(self) -> list[AccountRead]:
        return await self._repository.get_all_with_balance()

    async def create_account(self, data: AccountCreate) -> AccountRead:
        account = await self._repository.create(data.model_dump())
        read = await self._repository.get_with_balance(account.id)
        if read is None:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Account creation failed")
        return read

    async def get_account(self, account_id: uuid.UUID) -> AccountRead:
        read = await self._repository.get_with_balance(account_id)
        if read is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
        return read
