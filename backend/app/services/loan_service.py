import uuid
from fastapi import HTTPException, status
from app.models.transaction import TransactionType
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


class LoanService:
    def __init__(
        self,
        loan_repository: LoanRepository,
        account_repository: AccountRepository,
        transaction_repository: TransactionRepository,
    ) -> None:
        self._loans = loan_repository
        self._accounts = account_repository
        self._transactions = transaction_repository

    async def get_loans(self) -> list[LoanRead]:
        loans = await self._loans.get_all()
        return [self._loans.to_read(loan) for loan in loans]

    async def get_loan_detail(self, loan_id: uuid.UUID) -> LoanDetailRead:
        loan = await self._loans.get_by_id(loan_id)
        if loan is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loan not found")
        return self._loans.to_detail_read(loan)

    async def create_loan(self, data: LoanCreate) -> LoanRead:
        account = await self._accounts.get_by_id(data.account_id)
        if account is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")

        loan = await self._loans.create({
            "borrower_name": data.borrower_name,
            "account_id": data.account_id,
            "note": data.note,
        })

        await self._transactions.create({
            "account_id": data.account_id,
            "type": TransactionType.expense,
            "amount": data.amount,
            "date": data.date,
            "note": data.note,
            "category_id": None,
            "loan_id": loan.id,
        })

        refreshed = await self._loans.get_by_id(loan.id)
        return self._loans.to_read(refreshed)  # type: ignore[arg-type]

    async def add_disbursement(self, loan_id: uuid.UUID, data: LoanDisbursementCreate) -> LoanRead:
        loan = await self._loans.get_by_id(loan_id)
        if loan is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loan not found")

        await self._transactions.create({
            "account_id": loan.account_id,
            "type": TransactionType.expense,
            "amount": data.amount,
            "date": data.date,
            "note": data.note,
            "category_id": None,
            "loan_id": loan_id,
        })

        refreshed = await self._loans.get_by_id(loan_id)
        return self._loans.to_read(refreshed)  # type: ignore[arg-type]

    async def add_repayment(self, loan_id: uuid.UUID, data: LoanRepaymentCreate) -> LoanRead:
        loan = await self._loans.get_by_id(loan_id)
        if loan is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loan not found")

        await self._transactions.create({
            "account_id": loan.account_id,
            "type": TransactionType.income,
            "amount": data.amount,
            "date": data.date,
            "note": data.note,
            "category_id": None,
            "loan_id": loan_id,
        })

        refreshed = await self._loans.get_by_id(loan_id)
        return self._loans.to_read(refreshed)  # type: ignore[arg-type]

    async def delete_loan(self, loan_id: uuid.UUID) -> None:
        loan = await self._loans.get_by_id(loan_id)
        if loan is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loan not found")
        await self._loans.delete_by_id(loan_id)
