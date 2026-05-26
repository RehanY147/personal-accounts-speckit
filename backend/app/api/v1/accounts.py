import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.repositories.account_repository import AccountRepository
from app.schemas.account import AccountCreate, AccountRead
from app.services.account_service import AccountService

router = APIRouter(prefix="/accounts", tags=["accounts"])


def get_account_service(session: AsyncSession = Depends(get_db)) -> AccountService:
    return AccountService(AccountRepository(session))


@router.get("", response_model=list[AccountRead])
async def list_accounts(service: AccountService = Depends(get_account_service)) -> list[AccountRead]:
    return await service.list_accounts()


@router.post("", response_model=AccountRead, status_code=status.HTTP_201_CREATED)
async def create_account(
    payload: AccountCreate,
    service: AccountService = Depends(get_account_service),
) -> AccountRead:
    try:
        return await service.create_account(payload)
    except IntegrityError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Account name already exists")


@router.get("/{account_id}", response_model=AccountRead)
async def get_account(
    account_id: uuid.UUID,
    service: AccountService = Depends(get_account_service),
) -> AccountRead:
    return await service.get_account(account_id)
