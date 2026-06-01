from fastapi import APIRouter
from app.api.v1 import accounts, categories, loans, transactions

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(accounts.router)
api_router.include_router(transactions.router)
api_router.include_router(transactions.transfer_router)
api_router.include_router(categories.router)
api_router.include_router(loans.router)
