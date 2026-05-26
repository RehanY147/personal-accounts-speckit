import uuid
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.repositories.account_repository import AccountRepository
from app.repositories.category_repository import CategoryRepository
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.transaction import PaginatedTransactions, TransactionCreate, TransactionRead, TransactionUpdate
from app.services.transaction_service import TransactionService

router = APIRouter(prefix="/accounts/{account_id}/transactions", tags=["transactions"])


def get_transaction_service(session: AsyncSession = Depends(get_db)) -> TransactionService:
    return TransactionService(
        TransactionRepository(session),
        AccountRepository(session),
        CategoryRepository(session),
    )


@router.get("", response_model=PaginatedTransactions)
async def list_transactions(
    account_id: uuid.UUID,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    service: TransactionService = Depends(get_transaction_service),
) -> PaginatedTransactions:
    return await service.list_transactions(account_id, limit, offset)


@router.post("", response_model=TransactionRead, status_code=status.HTTP_201_CREATED)
async def create_transaction(
    account_id: uuid.UUID,
    payload: TransactionCreate,
    service: TransactionService = Depends(get_transaction_service),
) -> TransactionRead:
    return await service.create_transaction(account_id, payload)


@router.patch("/{transaction_id}", response_model=TransactionRead)
async def update_transaction(
    account_id: uuid.UUID,
    transaction_id: uuid.UUID,
    payload: TransactionUpdate,
    service: TransactionService = Depends(get_transaction_service),
) -> TransactionRead:
    return await service.update_transaction(account_id, transaction_id, payload)
