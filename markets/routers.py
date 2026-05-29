from typing import Annotated
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from account.models import User, UserRole
from account.permissions import RoleChecker
from database import get_session
from markets.models import Market
from markets.schemas import MarketCreate, MarketOut, MarketUpdate
from markets.views import (
    create_market, delete_market, get_market, get_market_by_slug,
    list_markets, list_seller_markets, update_market,
)
from products.models import Product
from reviews.models import Review

router = APIRouter(prefix="/markets", tags=["markets"])
stores_router = APIRouter(prefix="/stores", tags=["stores"])
seller_required = RoleChecker([UserRole.seller, UserRole.admin])


@router.post("", response_model=MarketOut, status_code=status.HTTP_201_CREATED)
async def create_market_endpoint(
    payload: MarketCreate,
    session: Annotated[Session, Depends(get_session)],
    seller: Annotated[User, Depends(seller_required)],
) -> Market:
    return await create_market(session, seller, payload)


@router.get("", response_model=list[MarketOut])
async def list_markets_endpoint(
    session: Annotated[Session, Depends(get_session)],
    active_only: bool = Query(default=True),
) -> list[Market]:
    return await list_markets(session, active_only)


@router.get("/mine", response_model=list[MarketOut])
async def list_my_markets_endpoint(
    session: Annotated[Session, Depends(get_session)],
    seller: Annotated[User, Depends(seller_required)],
) -> list[Market]:
    return await list_seller_markets(session, seller)


@router.get("/slug/{slug}", response_model=MarketOut)
async def get_market_by_slug_endpoint(slug: str, session: Annotated[Session, Depends(get_session)]) -> Market:
    return await get_market_by_slug(session, slug)


@router.get("/{market_id}", response_model=MarketOut)
async def get_market_endpoint(market_id: int, session: Annotated[Session, Depends(get_session)]) -> Market:
    return await get_market(session, market_id)


@router.patch("/{market_id}", response_model=MarketOut)
async def update_market_endpoint(
    market_id: int,
    payload: MarketUpdate,
    session: Annotated[Session, Depends(get_session)],
    seller: Annotated[User, Depends(seller_required)],
) -> Market:
    return await update_market(session, market_id, seller, payload)


@router.delete("/{market_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_market_endpoint(
    market_id: int,
    session: Annotated[Session, Depends(get_session)],
    seller: Annotated[User, Depends(seller_required)],
) -> Response:
    await delete_market(session, market_id, seller)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@stores_router.get("", response_model=list[MarketOut])
async def list_stores_endpoint(
    session: Annotated[Session, Depends(get_session)],
    active_only: bool = Query(default=True),
) -> list[Market]:
    return await list_markets(session, active_only)


@stores_router.get("/{store_id}")
async def store_page(
    store_id: int,
    session: Annotated[Session, Depends(get_session)],
    category_id: int | None = Query(default=None),
    sort: str = Query(default="newest", pattern="^(newest|rating)$"),
) -> dict:
    market = await get_market(session, store_id)
    product_query = select(Product).where(Product.market_id == store_id, Product.is_active.is_(True))
    if category_id is not None:
        product_query = product_query.where(Product.category_id == category_id)
    if sort == "rating":
        product_query = product_query.order_by(Product.average_rating.desc(), Product.id.desc())
    else:
        product_query = product_query.order_by(Product.created_at.desc(), Product.id.desc())
    products = list(session.execute(product_query).scalars().all())
    review_rows = list(
        session.execute(
            select(Review).join(Product, Product.id == Review.product_id).where(Product.market_id == store_id).order_by(Review.id.desc())
        ).scalars().all()
    )
    created_at = market.created_at
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)
    return {
        "id": market.id,
        "name": market.name,
        "slug": market.slug,
        "description": market.description,
        "rating": market.average_rating,
        "founded_at": market.created_at,
        "works_for_days": (datetime.now(timezone.utc) - created_at).days,
        "owner": {
            "id": market.seller.id,
            "full_name": market.seller.full_name,
            "email": market.seller.email,
            "role": market.seller.role,
        },
        "reviews": review_rows,
        "products": products,
    }
