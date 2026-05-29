from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from account.models import User
from markets.models import Market
from orders_cart.models import Order, OrderStatus
from products.models import Product
from products.views import get_product
from reviews.models import Review
from reviews.schemas import ReviewCreate


async def create_review(session: Session, user: User, payload: ReviewCreate) -> Review:
    product = await get_product(session, payload.product_id)
    delivered_order = session.execute(
        select(Order).where(
            Order.buyer_id == user.id,
            Order.product_id == payload.product_id,
            Order.status == OrderStatus.Delivered,
        )
    ).scalar_one_or_none()
    if delivered_order is None:
        raise HTTPException(status_code=403, detail="You can review a product only after delivered order")
    review = Review(user_id=user.id, product_id=payload.product_id, rating=payload.rating, text=payload.text)
    session.add(review)
    session.flush()
    await recalculate_product_average_rating(session, product.id)
    await recalculate_market_average_rating(session, product.market_id)
    session.commit()
    session.refresh(review)
    return review


async def list_product_reviews(session: Session, product_id: int) -> list[Review]:
    await get_product(session, product_id)
    result = session.execute(select(Review).where(Review.product_id == product_id).order_by(Review.id.desc()))
    return list(result.scalars().all())


async def get_review(session: Session, review_id: int) -> Review:
    result = session.execute(select(Review).where(Review.id == review_id))
    review = result.scalar_one_or_none()
    if review is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
    return review


async def delete_review(session: Session, user: User, review_id: int) -> None:
    review = await get_review(session, review_id)
    if review.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can delete only your own reviews")
    product = await get_product(session, review.product_id)
    session.delete(review)
    session.flush()
    await recalculate_product_average_rating(session, product.id)
    await recalculate_market_average_rating(session, product.market_id)
    session.commit()


async def recalculate_product_average_rating(session: Session, product_id: int) -> Decimal:
    result = session.execute(select(func.avg(Review.rating), func.count(Review.id)).where(Review.product_id == product_id))
    average, count = result.one()
    rounded_average = Decimal("0.00") if average is None else Decimal(str(average)).quantize(Decimal("0.01"))
    product = session.execute(select(Product).where(Product.id == product_id)).scalar_one()
    product.average_rating = rounded_average
    product.total_reviews = int(count or 0)
    return rounded_average


async def recalculate_market_average_rating(session: Session, market_id: int) -> Decimal:
    result = session.execute(
        select(func.avg(Review.rating))
        .join(Product, Product.id == Review.product_id)
        .where(Product.market_id == market_id)
    )
    average = result.scalar_one_or_none()
    rounded_average = Decimal("0.00") if average is None else Decimal(str(average)).quantize(Decimal("0.01"))
    market_result = session.execute(select(Market).where(Market.id == market_id))
    market = market_result.scalar_one()
    market.average_rating = rounded_average
    return rounded_average
