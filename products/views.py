from datetime import datetime
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from account.models import User, UserRole
from categories.views import get_active_category
from markets.views import get_market, get_owned_market
from orders_cart.models import Order, OrderStatus
from products.models import Discount, DiscountScope, Product, ProductImage, ProductVariant, ProductView
from products.schemas import DiscountCreate, ProductCreate, ProductImageIn, ProductUpdate, ProductVariantIn, ProductVariantUpdate
from reviews.models import Review


async def create_product(session: Session, seller: User, payload: ProductCreate) -> Product:
    if seller.role == UserRole.admin:
        await get_market(session, payload.market_id)
    else:
        await get_owned_market(session, payload.market_id, seller)

    data = payload.model_dump(exclude={"images", "variants"})
    if payload.category_id is not None:
        category = await get_active_category(session, payload.category_id)
        data["category"] = category.name
    if not data.get("category"):
        raise HTTPException(status_code=422, detail="category or category_id is required")

    product = Product(**data)
    session.add(product)
    session.flush()

    # Add images
    for img in payload.images:
        session.add(ProductImage(product_id=product.id, **img.model_dump()))

    # Add variants
    for var in payload.variants:
        session.add(ProductVariant(product_id=product.id, **var.model_dump()))

    session.commit()
    session.refresh(product)
    return product


async def list_products(session: Session, limit: int = 50, offset: int = 0,
                        market_id: int | None = None, active_only: bool = True) -> list[Product]:
    q = select(Product).order_by(Product.id.desc()).limit(limit).offset(offset)
    if active_only:
        q = q.where(Product.is_active.is_(True))
    if market_id is not None:
        q = q.where(Product.market_id == market_id)
    result = session.execute(q)
    return list(result.scalars().all())


async def get_product(session: Session, product_id: int) -> Product:
    result = session.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


async def track_product_view(session: Session, product_id: int, user: User | None = None) -> None:
    session.add(ProductView(product_id=product_id, user_id=user.id if user else None))
    session.commit()


def _discount_matches(discount: Discount, product: Product, now: datetime) -> bool:
    starts_at = discount.starts_at.replace(tzinfo=None) if discount.starts_at.tzinfo else discount.starts_at
    ends_at = discount.ends_at.replace(tzinfo=None) if discount.ends_at.tzinfo else discount.ends_at
    if not discount.is_active or starts_at > now or ends_at < now:
        return False
    if discount.scope == DiscountScope.product:
        return discount.product_id == product.id
    if discount.scope == DiscountScope.category:
        return discount.category_id is not None and discount.category_id == product.category_id
    return discount.market_id == product.market_id


def calculate_discounted_unit_price(session: Session, product: Product, variant: ProductVariant | None = None) -> Decimal:
    unit_price = Decimal(str(product.price))
    if variant is not None:
        unit_price += Decimal(str(variant.price_delta))
    now = datetime.utcnow()
    discounts = session.execute(
        select(Discount).where(Discount.market_id == product.market_id, Discount.is_active.is_(True))
    ).scalars().all()
    matching = [discount for discount in discounts if _discount_matches(discount, product, now)]
    if not matching:
        return unit_price
    best_percent = max(Decimal(str(discount.percent)) for discount in matching)
    return (unit_price * (Decimal("100") - best_percent) / Decimal("100")).quantize(Decimal("0.01"))


async def create_discount(session: Session, market_id: int, seller: User, payload: DiscountCreate) -> Discount:
    await get_owned_market(session, market_id, seller) if seller.role != UserRole.admin else await get_market(session, market_id)
    if payload.ends_at <= payload.starts_at:
        raise HTTPException(status_code=422, detail="ends_at must be later than starts_at")
    if payload.scope == DiscountScope.product:
        if payload.product_id is None:
            raise HTTPException(status_code=422, detail="product_id is required for product discount")
        product = await get_product(session, payload.product_id)
        if product.market_id != market_id:
            raise HTTPException(status_code=403, detail="Product does not belong to this market")
    if payload.scope == DiscountScope.category and payload.category_id is None:
        raise HTTPException(status_code=422, detail="category_id is required for category discount")
    discount = Discount(market_id=market_id, **payload.model_dump())
    session.add(discount)
    session.commit()
    session.refresh(discount)
    return discount


async def list_market_discounts(session: Session, market_id: int, seller: User) -> list[Discount]:
    await get_owned_market(session, market_id, seller) if seller.role != UserRole.admin else await get_market(session, market_id)
    result = session.execute(select(Discount).where(Discount.market_id == market_id).order_by(Discount.id.desc()))
    return list(result.scalars().all())


async def recommend_similar_products(session: Session, product_id: int, limit: int = 8) -> list[tuple[Product, float, list[str]]]:
    product = await get_product(session, product_id)
    candidates = session.execute(
        select(Product).where(Product.id != product_id, Product.is_active.is_(True)).limit(250)
    ).scalars().all()
    source_tags = {tag.strip().lower() for tag in product.tags.split(",") if tag.strip()}
    scored: list[tuple[Product, float, list[str]]] = []
    bought_by = select(Order.buyer_id).where(Order.product_id == product_id)
    co_purchases = {
        row[0]: row[1]
        for row in session.execute(
            select(Order.product_id, func.count(Order.id))
            .where(Order.buyer_id.in_(bought_by), Order.product_id != product_id)
            .group_by(Order.product_id)
        ).all()
    }
    viewed_by = select(ProductView.user_id).where(ProductView.product_id == product_id, ProductView.user_id.is_not(None))
    co_views = {
        row[0]: row[1]
        for row in session.execute(
            select(ProductView.product_id, func.count(ProductView.id))
            .where(ProductView.user_id.in_(viewed_by), ProductView.product_id != product_id)
            .group_by(ProductView.product_id)
        ).all()
    }
    for candidate in candidates:
        score = 0.0
        reasons: list[str] = []
        tags = {tag.strip().lower() for tag in candidate.tags.split(",") if tag.strip()}
        tag_overlap = len(source_tags & tags)
        if tag_overlap:
            score += tag_overlap * 3
            reasons.append("tags")
        if candidate.category_id and candidate.category_id == product.category_id:
            score += 2
            reasons.append("category")
        if candidate.category == product.category:
            score += 1
        rating = float(candidate.average_rating or 0)
        if rating:
            score += rating / 2
            reasons.append("rating")
        if candidate.id in co_purchases:
            score += float(co_purchases[candidate.id]) * 4
            reasons.append("co-purchases")
        if candidate.id in co_views:
            score += float(co_views[candidate.id]) * 2
            reasons.append("view-history")
        if score > 0:
            scored.append((candidate, round(score, 2), reasons or ["popularity"]))
    scored.sort(key=lambda item: (item[1], item[0].total_sold, item[0].id), reverse=True)
    return scored[:limit]


async def recommend_home_products(
    session: Session, user: User | None = None, limit: int = 12
) -> list[tuple[Product, float, list[str]]]:
    if user is not None:
        viewed = session.execute(
            select(ProductView.product_id).where(ProductView.user_id == user.id).order_by(ProductView.id.desc()).limit(10)
        ).scalars().all()
        purchased = session.execute(
            select(Order.product_id).where(Order.buyer_id == user.id).order_by(Order.id.desc()).limit(10)
        ).scalars().all()
        seed_ids = [*viewed, *purchased]
        merged: dict[int, tuple[Product, float, list[str]]] = {}
        for seed_id in seed_ids:
            for product, score, reasons in await recommend_similar_products(session, seed_id, limit=limit):
                current = merged.get(product.id)
                if current is None or current[1] < score:
                    merged[product.id] = (product, score + 3, ["personalized", *reasons])
        if merged:
            return sorted(merged.values(), key=lambda item: item[1], reverse=True)[:limit]
    result = session.execute(
        select(Product)
        .where(Product.is_active.is_(True))
        .order_by(desc(Product.total_sold), desc(Product.average_rating), desc(Product.id))
        .limit(limit)
    )
    return [(product, float(product.total_sold) + float(product.average_rating or 0), ["popular", "trending"]) for product in result.scalars().all()]


async def ensure_product_owner(session: Session, product: Product, seller: User) -> None:
    if seller.role == UserRole.admin:
        return
    await get_owned_market(session, product.market_id, seller)


async def update_product(session: Session, product_id: int, seller: User, payload: ProductUpdate) -> Product:
    product = await get_product(session, product_id)
    await ensure_product_owner(session, product, seller)
    updates = payload.model_dump(exclude_unset=True)
    if payload.category_id is not None:
        category = await get_active_category(session, payload.category_id)
        updates["category"] = category.name
    for field, value in updates.items():
        setattr(product, field, value)
    session.commit()
    session.refresh(product)
    return product


async def delete_product(session: Session, product_id: int, seller: User) -> None:
    product = await get_product(session, product_id)
    await ensure_product_owner(session, product, seller)
    session.delete(product)
    session.commit()


async def subtract_inventory(session: Session, product_id: int, quantity: int,
                              variant_id: int | None = None) -> Product:
    product = await get_product(session, product_id)
    if quantity <= 0:
        raise HTTPException(status_code=400, detail="Quantity must be greater than zero")
    if variant_id is not None:
        result = session.execute(
            select(ProductVariant).where(ProductVariant.id == variant_id, ProductVariant.product_id == product_id)
        )
        variant = result.scalar_one_or_none()
        if variant is None:
            raise HTTPException(status_code=404, detail="Variant not found")
        if variant.stock_count < quantity:
            raise HTTPException(status_code=409, detail=f"Insufficient variant stock for {product.name}")
        variant.stock_count -= quantity
    else:
        if product.stock_count < quantity:
            raise HTTPException(status_code=409, detail=f"Insufficient stock for {product.name}")
        product.stock_count -= quantity
    return product


# ─── Image endpoints ──────────────────────────────────────────────────────────

async def add_product_image(session: Session, product_id: int, seller: User, payload: ProductImageIn) -> ProductImage:
    product = await get_product(session, product_id)
    await ensure_product_owner(session, product, seller)
    if payload.is_primary:
        # unset previous primary
        for img in product.images:
            img.is_primary = False
    img = ProductImage(product_id=product_id, **payload.model_dump())
    session.add(img)
    session.commit()
    session.refresh(img)
    return img


async def delete_product_image(session: Session, product_id: int, image_id: int, seller: User) -> None:
    product = await get_product(session, product_id)
    await ensure_product_owner(session, product, seller)
    result = session.execute(
        select(ProductImage).where(ProductImage.id == image_id, ProductImage.product_id == product_id)
    )
    img = result.scalar_one_or_none()
    if img is None:
        raise HTTPException(status_code=404, detail="Image not found")
    session.delete(img)
    session.commit()


# ─── Variant endpoints ────────────────────────────────────────────────────────

async def add_product_variant(session: Session, product_id: int, seller: User, payload: ProductVariantIn) -> ProductVariant:
    product = await get_product(session, product_id)
    await ensure_product_owner(session, product, seller)
    # Check SKU unique
    existing = session.execute(select(ProductVariant).where(ProductVariant.sku == payload.sku)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail=f"SKU '{payload.sku}' already exists")
    variant = ProductVariant(product_id=product_id, **payload.model_dump())
    session.add(variant)
    session.commit()
    session.refresh(variant)
    return variant


async def update_product_variant(
    session: Session, product_id: int, variant_id: int, seller: User, payload: ProductVariantUpdate
) -> ProductVariant:
    product = await get_product(session, product_id)
    await ensure_product_owner(session, product, seller)
    result = session.execute(
        select(ProductVariant).where(ProductVariant.id == variant_id, ProductVariant.product_id == product_id)
    )
    variant = result.scalar_one_or_none()
    if variant is None:
        raise HTTPException(status_code=404, detail="Variant not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(variant, field, value)
    session.commit()
    session.refresh(variant)
    return variant


async def delete_product_variant(session: Session, product_id: int, variant_id: int, seller: User) -> None:
    product = await get_product(session, product_id)
    await ensure_product_owner(session, product, seller)
    result = session.execute(
        select(ProductVariant).where(ProductVariant.id == variant_id, ProductVariant.product_id == product_id)
    )
    variant = result.scalar_one_or_none()
    if variant is None:
        raise HTTPException(status_code=404, detail="Variant not found")
    session.delete(variant)
    session.commit()
