import uuid
from decimal import Decimal
from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from account.models import Account, User, UserRole
from account.views import get_user_by_id
from markets.views import get_owned_market
from markets.models import Market
from notifications.views import create_notification
from orders_cart.models import Order, OrderStatus, Payment, PaymentStatus
from payment.schemas import TopUpIn
from products.models import Product


async def get_account(session: Session, user: User) -> Account:
    result = session.execute(select(Account).where(Account.user_id == user.id))
    account = result.scalar_one_or_none()
    if account is None:
        raise HTTPException(status_code=404, detail="Account not found")
    return account


async def top_up_balance(session: Session, user: User, payload: TopUpIn) -> Account:
    """Simulate depositing funds — in production replace with real payment gateway."""
    account = await get_account(session, user)

    # Simulate payment gateway: generate a fake external_id
    external_id = f"topup_{uuid.uuid4().hex}"

    payment = Payment(
        account_id=account.id,
        order_id=None,
        amount=payload.amount,
        currency=payload.currency,
        status=PaymentStatus.Succeeded,
        provider="internal_topup",
        external_id=external_id,
    )
    session.add(payment)

    account.balance = Decimal(str(account.balance)) + payload.amount
    session.commit()
    session.refresh(account)

    await create_notification(
        session,
        user.id,
        f"Balance topped up: +{payload.amount} {payload.currency}. New balance: {account.balance}",
    )
    return account


async def admin_top_up_balance(session: Session, admin: User, target_user_id: int, payload: TopUpIn) -> Account:
    target_user = await get_user_by_id(session, target_user_id)
    if target_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    account = await get_account(session, target_user)
    payment = Payment(
        account_id=account.id,
        order_id=None,
        amount=payload.amount,
        currency=payload.currency,
        status=PaymentStatus.Succeeded,
        provider="admin_topup",
        external_id=f"admin_{admin.id}_topup_{target_user.id}",
    )
    session.add(payment)
    account.balance = Decimal(str(account.balance)) + payload.amount
    session.commit()
    session.refresh(account)
    await create_notification(
        session,
        target_user.id,
        f"Administrator topped up your balance: +{payload.amount} {payload.currency}.",
    )
    return account


async def pay_for_order(session: Session, user: User, order_id: int) -> Payment:
    """Pay for an order using account balance."""
    account = await get_account(session, user)

    # Get order
    result = session.execute(
        select(Order).where(Order.id == order_id, Order.buyer_id == user.id)
    )
    order = result.scalar_one_or_none()
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")

    if order.status != OrderStatus.Pending:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Order is already {order.status.value}. Only Pending orders can be paid.",
        )

    # Check for existing successful payment
    existing = session.execute(
        select(Payment).where(
            Payment.order_id == order_id,
            Payment.status == PaymentStatus.Succeeded,
        )
    )
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Order has already been paid",
        )

    # Check balance
    balance = Decimal(str(account.balance))
    if balance < order.total_price:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=f"Insufficient balance. Required: {order.total_price}, Available: {balance}",
        )

    account.balance = balance - order.total_price

    # Create payment record
    external_id = f"order_{order_id}_{uuid.uuid4().hex}"
    payment = Payment(
        account_id=account.id,
        order_id=order.id,
        amount=order.total_price,
        currency=account.currency,
        status=PaymentStatus.Succeeded,
        provider="balance",
        external_id=external_id,
    )
    session.add(payment)

    order.status = OrderStatus.Paid

    session.commit()
    session.refresh(payment)

    await create_notification(
        session,
        user.id,
        f"Payment successful for Order #{order_id}. Amount: {order.total_price} {account.currency}",
    )
    return payment


async def list_payments(session: Session, user: User) -> list[Payment]:
    account = await get_account(session, user)
    result = session.execute(
        select(Payment)
        .where(Payment.account_id == account.id)
        .order_by(Payment.id.desc())
    )
    return list(result.scalars().all())


async def buyer_finance_report(
    session: Session,
    user: User,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    operation_type: str | None = None,
) -> dict:
    account = await get_account(session, user)
    q = select(Payment).where(Payment.account_id == account.id)
    if date_from is not None:
        q = q.where(Payment.created_at >= date_from)
    if date_to is not None:
        q = q.where(Payment.created_at <= date_to)
    if operation_type:
        q = q.where(Payment.provider == operation_type)
    payments = list(session.execute(q.order_by(Payment.id.desc())).scalars().all())
    all_payments = session.execute(select(Payment).where(Payment.account_id == account.id)).scalars().all()
    spent_total = sum((-Decimal(str(p.amount)) for p in all_payments if Decimal(str(p.amount)) < 0), Decimal("0.00"))
    top_up_total = sum((Decimal(str(p.amount)) for p in all_payments if p.provider.endswith("topup")), Decimal("0.00"))
    income_total = sum((Decimal(str(p.amount)) for p in all_payments if p.provider == "store_income"), Decimal("0.00"))
    return {
        "current_balance": account.balance,
        "spent_total": spent_total,
        "top_up_total": top_up_total,
        "income_total": income_total,
        "payments": payments,
    }


async def store_finance_report(
    session: Session,
    seller: User,
    market_id: int,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
) -> dict:
    if seller.role == UserRole.admin:
        market = session.execute(select(Market).where(Market.id == market_id)).scalar_one_or_none()
        if market is None:
            raise HTTPException(status_code=404, detail="Market not found")
    else:
        market = await get_owned_market(session, market_id, seller)
    order_q = (
        select(Order)
        .join(Product, Product.id == Order.product_id)
        .where(Product.market_id == market.id)
    )
    if date_from is not None:
        order_q = order_q.where(Order.created_at >= date_from)
    if date_to is not None:
        order_q = order_q.where(Order.created_at <= date_to)
    period_orders = list(session.execute(order_q).scalars().all())

    all_orders = list(
        session.execute(
            select(Order).join(Product, Product.id == Order.product_id).where(Product.market_id == market.id)
        ).scalars().all()
    )
    total_income = sum((Decimal(str(order.total_price)) for order in all_orders), Decimal("0.00"))
    period_income = sum((Decimal(str(order.total_price)) for order in period_orders), Decimal("0.00"))

    top_rows = session.execute(
        select(Product.id, Product.name, func.sum(Order.total_price).label("revenue"), func.sum(Order.quantity).label("quantity"))
        .join(Order, Order.product_id == Product.id)
        .where(Product.market_id == market.id)
        .group_by(Product.id, Product.name)
        .order_by(func.sum(Order.total_price).desc())
        .limit(10)
    ).all()
    dynamics = session.execute(
        select(func.date(Order.created_at).label("date"), func.sum(Order.total_price).label("revenue"), func.count(Order.id).label("orders"))
        .join(Product, Product.id == Order.product_id)
        .where(Product.market_id == market.id)
        .group_by(func.date(Order.created_at))
        .order_by(func.date(Order.created_at).asc())
    ).all()
    seller_account = await get_account(session, market.seller)
    payments = list(
        session.execute(
            select(Payment)
            .where(Payment.account_id == seller_account.id, Payment.provider == "store_income")
            .order_by(Payment.id.desc())
        ).scalars().all()
    )
    return {
        "market_id": market.id,
        "total_income": total_income,
        "period_income": period_income,
        "top_products_by_revenue": [
            {"product_id": row.id, "name": row.name, "revenue": row.revenue or Decimal("0.00"), "quantity": row.quantity or 0}
            for row in top_rows
        ],
        "sales_dynamics": [
            {"date": row.date, "revenue": row.revenue or Decimal("0.00"), "orders": row.orders or 0}
            for row in dynamics
        ],
        "payments": payments,
    }
