from decimal import Decimal
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from orders_cart.models import PaymentStatus


class TopUpIn(BaseModel):
    """Add funds to account balance."""
    amount: Decimal = Field(gt=0, le=100_000, decimal_places=2)
    currency: str = Field(default="USD", min_length=3, max_length=3)


class AdminTopUpIn(TopUpIn):
    user_id: int = Field(gt=0)


class PayOrderIn(BaseModel):
    """Pay for an existing order from account balance."""
    order_id: int = Field(gt=0)


class AccountBalanceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    balance: Decimal
    currency: str


class PaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    account_id: int
    order_id: int | None
    amount: Decimal
    currency: str
    status: PaymentStatus
    provider: str
    external_id: str
    created_at: datetime


class BuyerFinanceReport(BaseModel):
    current_balance: Decimal
    spent_total: Decimal
    top_up_total: Decimal
    income_total: Decimal
    payments: list[PaymentOut]


class StoreFinanceReport(BaseModel):
    market_id: int
    total_income: Decimal
    period_income: Decimal
    top_products_by_revenue: list[dict[str, int | str | Decimal]]
    sales_dynamics: list[dict[str, int | str | Decimal]]
    payments: list[PaymentOut]
