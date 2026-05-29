from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from account.models import Account, User, UserRole
from delivery.views import get_owned_address
from notifications.views import create_notification
from orders_cart.models import Cart, CartItem, Order, OrderStatus, Payment, PaymentStatus
from orders_cart.schemas import CartItemIn, CheckoutCreate, OrderCreate
from products.models import ProductVariant
from products.views import calculate_discounted_unit_price, get_product, subtract_inventory


async def get_or_create_active_cart(session: Session, user: User) -> Cart:
    result = session.execute(
        select(Cart).where(Cart.user_id == user.id, Cart.is_active.is_(True)).order_by(Cart.id.desc())
    )
    cart = result.scalars().first()
    if cart is not None:
        return cart
    cart = Cart(user_id=user.id)
    session.add(cart)
    session.flush()
    return cart


async def get_active_cart(session: Session, user: User) -> Cart:
    cart = await get_or_create_active_cart(session, user)
    return cart


async def list_cart_items(session: Session, user: User) -> list[CartItem]:
    result = session.execute(
        select(CartItem).where(CartItem.user_id == user.id).order_by(CartItem.id.desc())
    )
    return list(result.scalars().all())


async def add_cart_item(session: Session, user: User, payload: CartItemIn) -> CartItem:
    cart = await get_or_create_active_cart(session, user)
    product = await get_product(session, payload.product_id)

    # Validate variant
    if payload.variant_id is not None:
        variant_result = session.execute(
            select(ProductVariant).where(
                ProductVariant.id == payload.variant_id,
                ProductVariant.product_id == payload.product_id,
                ProductVariant.is_active.is_(True),
            )
        )
        variant = variant_result.scalar_one_or_none()
        if variant is None:
            raise HTTPException(status_code=404, detail="Variant not found for this product")
        available = variant.stock_count
    else:
        available = product.stock_count

    if available < payload.quantity:
        raise HTTPException(status_code=409, detail="Requested quantity exceeds available stock")

    existing_q = select(CartItem).where(
        CartItem.user_id == user.id,
        CartItem.product_id == payload.product_id,
    )
    if payload.variant_id is not None:
        existing_q = existing_q.where(CartItem.variant_id == payload.variant_id)
    else:
        existing_q = existing_q.where(CartItem.variant_id.is_(None))

    result = session.execute(existing_q)
    cart_item = result.scalar_one_or_none()

    if cart_item is None:
        cart_item = CartItem(
            cart_id=cart.id,
            user_id=user.id,
            product_id=payload.product_id,
            variant_id=payload.variant_id,
            quantity=payload.quantity,
        )
        session.add(cart_item)
    else:
        new_qty = cart_item.quantity + payload.quantity
        if available < new_qty:
            raise HTTPException(status_code=409, detail="Requested quantity exceeds available stock")
        cart_item.quantity = new_qty
        cart_item.cart_id = cart.id

    session.commit()
    session.refresh(cart_item)
    return cart_item


async def update_cart_item_quantity(session: Session, user: User, cart_item_id: int, quantity: int) -> CartItem:
    result = session.execute(
        select(CartItem).where(CartItem.id == cart_item_id, CartItem.user_id == user.id)
    )
    cart_item = result.scalar_one_or_none()
    if cart_item is None:
        raise HTTPException(status_code=404, detail="Cart item not found")
    if quantity <= 0:
        session.delete(cart_item)
        session.commit()
        raise HTTPException(status_code=200, detail="Item removed")
    product = await get_product(session, cart_item.product_id)
    available = product.stock_count
    if cart_item.variant_id:
        vr = session.execute(select(ProductVariant).where(ProductVariant.id == cart_item.variant_id)).scalar_one_or_none()
        if vr:
            available = vr.stock_count
    if available < quantity:
        raise HTTPException(status_code=409, detail="Requested quantity exceeds available stock")
    cart_item.quantity = quantity
    session.commit()
    session.refresh(cart_item)
    return cart_item


async def remove_cart_item(session: Session, user: User, cart_item_id: int) -> None:
    result = session.execute(
        select(CartItem).where(CartItem.id == cart_item_id, CartItem.user_id == user.id)
    )
    cart_item = result.scalar_one_or_none()
    if cart_item is None:
        raise HTTPException(status_code=404, detail="Cart item not found")
    session.delete(cart_item)
    session.commit()


async def clear_cart(session: Session, user: User) -> None:
    result = session.execute(select(CartItem).where(CartItem.user_id == user.id))
    for item in result.scalars().all():
        session.delete(item)
    session.commit()


async def place_order(session: Session, user: User, payload: OrderCreate) -> Order:
    if payload.address_id is not None:
        await get_owned_address(session, payload.address_id, user)

    product = await subtract_inventory(session, payload.product_id, payload.quantity, payload.variant_id)

    variant = None
    if payload.variant_id is not None:
        variant = session.execute(
            select(ProductVariant).where(ProductVariant.id == payload.variant_id)
        ).scalar_one_or_none()
    unit_price = calculate_discounted_unit_price(session, product, variant)
    total_price = unit_price * payload.quantity

    order = Order(
        buyer_id=user.id,
        product_id=payload.product_id,
        variant_id=payload.variant_id,
        address_id=payload.address_id,
        quantity=payload.quantity,
        unit_price=unit_price,
        total_price=total_price,
        note=payload.note,
    )
    session.add(order)

    cart_q = select(CartItem).where(
        CartItem.user_id == user.id,
        CartItem.product_id == payload.product_id,
    )
    if payload.variant_id is not None:
        cart_q = cart_q.where(CartItem.variant_id == payload.variant_id)
    cart_item = session.execute(cart_q).scalar_one_or_none()
    if cart_item is not None:
        session.delete(cart_item)

    from markets.models import Market
    market = session.execute(
        select(Market).where(Market.id == product.market_id)
    ).scalar_one_or_none()
    if market:
        market.total_sales += payload.quantity

    product.total_sold += payload.quantity

    session.commit()
    session.refresh(order)
    await create_notification(session, user.id, f"Order #{order.id} placed successfully. Total: {total_price}")
    return order


def _get_or_create_account(session: Session, user_id: int) -> Account:
    account = session.execute(select(Account).where(Account.user_id == user_id)).scalar_one_or_none()
    if account is not None:
        return account
    account = Account(user_id=user_id)
    session.add(account)
    session.flush()
    return account


async def checkout_cart(session: Session, user: User, payload: CheckoutCreate) -> tuple[list[Order], Decimal]:
    if payload.address_id is not None:
        await get_owned_address(session, payload.address_id, user)

    items = await list_cart_items(session, user)
    if not items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    buyer_account = _get_or_create_account(session, user.id)
    total_amount = Decimal("0.00")
    prepared: list[tuple[CartItem, Decimal, Decimal]] = []

    for item in items:
        product = await get_product(session, item.product_id)
        variant = item.variant
        if variant is not None and variant.stock_count < item.quantity:
            raise HTTPException(status_code=409, detail=f"Insufficient variant stock for {product.name}")
        if variant is None and product.stock_count < item.quantity:
            raise HTTPException(status_code=409, detail=f"Insufficient stock for {product.name}")
        unit_price = calculate_discounted_unit_price(session, product, variant)
        line_total = unit_price * item.quantity
        prepared.append((item, unit_price, line_total))
        total_amount += line_total

    buyer_balance = Decimal(str(buyer_account.balance))
    if buyer_balance < total_amount:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=f"Insufficient balance. Required: {total_amount}, Available: {buyer_balance}",
        )

    buyer_account.balance = buyer_balance - total_amount
    orders: list[Order] = []
    seller_totals: dict[int, Decimal] = {}

    for item, unit_price, line_total in prepared:
        product = await subtract_inventory(session, item.product_id, item.quantity, item.variant_id)
        product.total_sold += item.quantity
        order = Order(
            buyer_id=user.id,
            product_id=item.product_id,
            variant_id=item.variant_id,
            address_id=payload.address_id,
            quantity=item.quantity,
            unit_price=unit_price,
            total_price=line_total,
            status=OrderStatus.Pending,
            note=payload.note,
        )
        session.add(order)
        session.flush()
        session.add(
            Payment(
                account_id=buyer_account.id,
                order_id=order.id,
                amount=-line_total,
                currency=buyer_account.currency,
                status=PaymentStatus.Succeeded,
                provider="order_debit",
                external_id=f"checkout_buyer_{order.id}",
            )
        )
        seller_totals[product.market.seller_id] = seller_totals.get(product.market.seller_id, Decimal("0.00")) + line_total
        if product.market:
            product.market.total_sales += item.quantity
        orders.append(order)
        session.delete(item)

    for seller_id, amount in seller_totals.items():
        seller_account = _get_or_create_account(session, seller_id)
        seller_account.balance = Decimal(str(seller_account.balance)) + amount
        session.add(
            Payment(
                account_id=seller_account.id,
                order_id=None,
                amount=amount,
                currency=seller_account.currency,
                status=PaymentStatus.Succeeded,
                provider="store_income",
                external_id=f"checkout_seller_{seller_id}_{len(orders)}",
            )
        )

    session.commit()
    for order in orders:
        session.refresh(order)

    for seller_id in seller_totals:
        await create_notification(
            session,
            seller_id,
            f"New order pending: buyer #{user.id}, amount {seller_totals[seller_id]}",
        )
    await create_notification(session, user.id, f"Checkout completed. Total: {total_amount}.")
    return orders, Decimal(str(buyer_account.balance))


async def list_orders(session: Session, user: User) -> list[Order]:
    result = session.execute(
        select(Order).where(Order.buyer_id == user.id).order_by(Order.id.desc())
    )
    return list(result.scalars().all())


async def get_order(session: Session, order_id: int, user: User) -> Order:
    result = session.execute(
        select(Order).where(Order.id == order_id, Order.buyer_id == user.id)
    )
    order = result.scalar_one_or_none()
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


async def cancel_order(session: Session, order_id: int, user: User) -> Order:
    order = await get_order(session, order_id, user)
    if order.status not in (OrderStatus.Pending,):
        raise HTTPException(status_code=400, detail=f"Cannot cancel order with status {order.status.value}")
    order.status = OrderStatus.Cancelled
    # Restore stock
    product = await get_product(session, order.product_id)
    if order.variant_id:
        vr = session.execute(
            select(ProductVariant).where(ProductVariant.id == order.variant_id)
        ).scalar_one_or_none()
        if vr:
            vr.stock_count += order.quantity
    else:
        product.stock_count += order.quantity
    session.commit()
    session.refresh(order)
    await create_notification(session, user.id, f"Order #{order_id} has been cancelled.")
    return order


async def update_order_status_by_seller(session: Session, order_id: int, seller: User, new_status: OrderStatus) -> Order:
    result = session.execute(select(Order).where(Order.id == order_id))
    order = result.scalar_one_or_none()
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    product = await get_product(session, order.product_id)
    if seller.role != UserRole.admin and product.market.seller_id != seller.id:
        raise HTTPException(status_code=403, detail="You can update only your store orders")
    transitions = {
        OrderStatus.Pending: {OrderStatus.Shipped, OrderStatus.Cancelled},
        OrderStatus.Shipped: {OrderStatus.Delivered},
    }
    if new_status not in transitions.get(order.status, set()):
        raise HTTPException(status_code=400, detail=f"Cannot change {order.status.value} to {new_status.value}")
    order.status = new_status
    session.commit()
    session.refresh(order)
    await create_notification(session, order.buyer_id, f"Order #{order.id} status changed to {order.status.value}.")
    return order


async def list_store_orders(session: Session, seller: User, market_id: int | None = None) -> list[Order]:
    from markets.models import Market
    from products.models import Product

    market_query = select(Market.id).where(Market.seller_id == seller.id)
    if market_id is not None:
        market_query = market_query.where(Market.id == market_id)
    if seller.role == UserRole.admin:
        product_query = select(Order).join(Product, Product.id == Order.product_id)
        if market_id is not None:
            product_query = product_query.where(Product.market_id == market_id)
    else:
        product_query = select(Order).join(Product, Product.id == Order.product_id).where(Product.market_id.in_(market_query))
    result = session.execute(product_query.order_by(Order.id.desc()))
    return list(result.scalars().all())
