from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from account.models import Account, User, UserRole
from account.permissions import RoleChecker
from account.views import get_current_user
from database import get_session
from orders_cart.models import Payment
from payment.schemas import (
    AccountBalanceOut, AdminTopUpIn, BuyerFinanceReport, PaymentOut,
    StoreFinanceReport,
)
from payment.views import (
    admin_top_up_balance, buyer_finance_report, get_account, list_payments,
    pay_for_order, store_finance_report,
)

router = APIRouter(prefix="/payment", tags=["payment"])
admin_required = RoleChecker([UserRole.admin])
seller_required = RoleChecker([UserRole.seller, UserRole.admin])


@router.get("/balance", response_model=AccountBalanceOut)
async def balance(
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> Account:
    return await get_account(session, user)


@router.post("/top-up", response_model=AccountBalanceOut)
async def topup(
    payload: AdminTopUpIn,
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(admin_required)],
) -> Account:
    return await admin_top_up_balance(session, user, payload.user_id, payload)


@router.post("/pay/{order_id}", response_model=PaymentOut, status_code=status.HTTP_201_CREATED)
async def pay(
    order_id: int,
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> Payment:
    return await pay_for_order(session, user, order_id)


@router.get("/history", response_model=list[PaymentOut])
async def payment_history(
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> list[Payment]:
    return await list_payments(session, user)


@router.get("/reports/me", response_model=BuyerFinanceReport)
async def my_finance_report(
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
    operation_type: str | None = Query(default=None),
) -> dict:
    return await buyer_finance_report(session, user, date_from, date_to, operation_type)


@router.get("/reports/stores/{market_id}", response_model=StoreFinanceReport)
async def store_report(
    market_id: int,
    session: Annotated[Session, Depends(get_session)],
    seller: Annotated[User, Depends(seller_required)],
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
) -> dict:
    return await store_finance_report(session, seller, market_id, date_from, date_to)
