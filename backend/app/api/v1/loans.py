import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.repositories.account_repository import AccountRepository
from app.repositories.loan_repository import LoanRepository
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.loan import (
    LoanCreate,
    LoanDetailRead,
    LoanDisbursementCreate,
    LoanRead,
    LoanRepaymentCreate,
)
from app.services.loan_service import LoanService

router = APIRouter(prefix="/loans", tags=["loans"])


def get_loan_service(session: AsyncSession = Depends(get_db)) -> LoanService:
    return LoanService(
        LoanRepository(session),
        AccountRepository(session),
        TransactionRepository(session),
    )


@router.get("", response_model=list[LoanRead])
async def list_loans(service: LoanService = Depends(get_loan_service)) -> list[LoanRead]:
    return await service.get_loans()


@router.post("", response_model=LoanRead, status_code=status.HTTP_201_CREATED)
async def create_loan(
    payload: LoanCreate,
    service: LoanService = Depends(get_loan_service),
) -> LoanRead:
    return await service.create_loan(payload)


@router.get("/{loan_id}", response_model=LoanDetailRead)
async def get_loan(
    loan_id: uuid.UUID,
    service: LoanService = Depends(get_loan_service),
) -> LoanDetailRead:
    return await service.get_loan_detail(loan_id)


@router.delete("/{loan_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_loan(
    loan_id: uuid.UUID,
    service: LoanService = Depends(get_loan_service),
) -> None:
    await service.delete_loan(loan_id)


@router.post("/{loan_id}/disbursements", response_model=LoanRead, status_code=status.HTTP_201_CREATED)
async def add_disbursement(
    loan_id: uuid.UUID,
    payload: LoanDisbursementCreate,
    service: LoanService = Depends(get_loan_service),
) -> LoanRead:
    return await service.add_disbursement(loan_id, payload)


@router.post("/{loan_id}/repayments", response_model=LoanRead, status_code=status.HTTP_201_CREATED)
async def add_repayment(
    loan_id: uuid.UUID,
    payload: LoanRepaymentCreate,
    service: LoanService = Depends(get_loan_service),
) -> LoanRead:
    return await service.add_repayment(loan_id, payload)
