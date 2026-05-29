from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from account.models import User, UserRole
from account.permissions import RoleChecker
from account.views import get_current_user
from database import get_session
from orders_cart.models import Cart, CartItem, Order, OrderStatus
from orders_cart.schemas import CartItemIn, CartItemOut, CheckoutCreate, CheckoutOut, OrderCreate, OrderOut
from orders_cart.views import (
    add_cart_item, cancel_order, checkout_cart, clear_cart, get_active_cart, get_order,
    list_cart_items, list_orders, list_store_orders, place_order, remove_cart_item,
    update_cart_item_quantity, update_order_status_by_seller,
)

router = APIRouter(tags=["cart", "orders"])
seller_required = RoleChecker([UserRole.seller, UserRole.admin])


# ─── Cart ─────────────────────────────────────────────────────────────────────

@router.get("/cart", response_model=list[CartItemOut])
async def cart(
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> list[CartItem]:
    return await list_cart_items(session, user)


@router.post("/cart", response_model=CartItemOut, status_code=status.HTTP_201_CREATED)
async def add_to_cart(
    payload: CartItemIn,
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> CartItem:
    return await add_cart_item(session, user, payload)


@router.patch("/cart/{cart_item_id}", response_model=CartItemOut)
async def update_cart_item(
    cart_item_id: int,
    quantity: int,
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> CartItem:
    return await update_cart_item_quantity(session, user, cart_item_id, quantity)


@router.delete("/cart/{cart_item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_from_cart(
    cart_item_id: int,
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> Response:
    await remove_cart_item(session, user, cart_item_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete("/cart", status_code=status.HTTP_204_NO_CONTENT)
async def clear_cart_endpoint(
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> Response:
    await clear_cart(session, user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ─── Orders ───────────────────────────────────────────────────────────────────

@router.post("/orders", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
async def checkout(
    payload: OrderCreate,
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> Order:
    return await place_order(session, user, payload)


@router.post("/orders/checkout", response_model=CheckoutOut, status_code=status.HTTP_201_CREATED)
async def checkout_cart_endpoint(
    payload: CheckoutCreate,
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> dict:
    orders, remaining_balance = await checkout_cart(session, user, payload)
    return {
        "orders": orders,
        "total_amount": sum(order.total_price for order in orders),
        "remaining_balance": remaining_balance,
    }


@router.get("/orders", response_model=list[OrderOut])
async def orders(
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> list[Order]:
    return await list_orders(session, user)


@router.get("/orders/{order_id}", response_model=OrderOut)
async def get_order_endpoint(
    order_id: int,
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> Order:
    return await get_order(session, order_id, user)


@router.post("/orders/{order_id}/cancel", response_model=OrderOut)
async def cancel_order_endpoint(
    order_id: int,
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> Order:
    return await cancel_order(session, order_id, user)


@router.get("/seller/orders", response_model=list[OrderOut])
async def seller_orders(
    session: Annotated[Session, Depends(get_session)],
    seller: Annotated[User, Depends(seller_required)],
    market_id: int | None = Query(default=None),
) -> list[Order]:
    return await list_store_orders(session, seller, market_id)


@router.patch("/seller/orders/{order_id}/status", response_model=OrderOut)
async def seller_update_order_status(
    order_id: int,
    new_status: OrderStatus,
    session: Annotated[Session, Depends(get_session)],
    seller: Annotated[User, Depends(seller_required)],
) -> Order:
    return await update_order_status_by_seller(session, order_id, seller, new_status)
