from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from orders_cart.models import OrderStatus
from products.schemas import ProductOut, ProductVariantOut


class CartItemIn(BaseModel):
    product_id: int = Field(gt=0)
    variant_id: int | None = Field(default=None, gt=0)
    quantity: int = Field(gt=0, le=999)


class CartItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    variant_id: int | None
    quantity: int
    product: ProductOut
    variant: ProductVariantOut | None


class CartOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    is_active: bool
    created_at: datetime
    items: list[CartItemOut]


class OrderCreate(BaseModel):
    product_id: int = Field(gt=0)
    variant_id: int | None = Field(default=None, gt=0)
    quantity: int = Field(gt=0, le=999)
    address_id: int | None = Field(default=None, gt=0)
    note: str = Field(default="", max_length=1000)


class CheckoutCreate(BaseModel):
    address_id: int | None = Field(default=None, gt=0)
    note: str = Field(default="", max_length=1000)


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    buyer_id: int
    product_id: int
    variant_id: int | None
    address_id: int | None
    quantity: int
    unit_price: Decimal
    total_price: Decimal
    status: OrderStatus
    note: str
    created_at: datetime


class CheckoutOut(BaseModel):
    orders: list[OrderOut]
    total_amount: Decimal
    remaining_balance: Decimal
