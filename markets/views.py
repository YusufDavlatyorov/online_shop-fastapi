import re

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from account.models import User
from markets.models import Market
from markets.schemas import MarketCreate, MarketUpdate


def _make_unique_slug(session: Session, base: str, exclude_id: int | None = None) -> str:
    base = re.sub(r"[^\w\s-]", "", base.lower().strip())
    base = re.sub(r"[\s_-]+", "-", base).strip("-")
    slug = base
    counter = 1
    while True:
        q = select(Market).where(Market.slug == slug)
        if exclude_id is not None:
            q = q.where(Market.id != exclude_id)
        exists = session.execute(q).scalar_one_or_none()
        if not exists:
            return slug
        slug = f"{base}-{counter}"
        counter += 1


async def create_market(session: Session, seller: User, payload: MarketCreate) -> Market:
    slug = payload.slug or _make_unique_slug(session, payload.name)
    # Ensure slug unique
    existing = session.execute(select(Market).where(Market.slug == slug)).scalar_one_or_none()
    if existing:
        slug = _make_unique_slug(session, payload.name)

    data = payload.model_dump(exclude={"slug"})
    market = Market(**data, slug=slug, seller_id=seller.id)
    session.add(market)
    session.commit()
    session.refresh(market)
    return market


async def list_markets(session: Session, active_only: bool = True) -> list[Market]:
    q = select(Market).order_by(Market.id.desc())
    if active_only:
        q = q.where(Market.is_active.is_(True))
    result = session.execute(q)
    return list(result.scalars().all())


async def list_seller_markets(session: Session, seller: User) -> list[Market]:
    result = session.execute(select(Market).where(Market.seller_id == seller.id).order_by(Market.id.desc()))
    return list(result.scalars().all())


async def get_market(session: Session, market_id: int) -> Market:
    result = session.execute(select(Market).where(Market.id == market_id))
    market = result.scalar_one_or_none()
    if market is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Market not found")
    return market


async def get_market_by_slug(session: Session, slug: str) -> Market:
    result = session.execute(select(Market).where(Market.slug == slug))
    market = result.scalar_one_or_none()
    if market is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Market not found")
    return market


async def get_owned_market(session: Session, market_id: int, seller: User) -> Market:
    market = await get_market(session, market_id)
    if market.seller_id != seller.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not own this market")
    return market


async def update_market(session: Session, market_id: int, seller: User, payload: MarketUpdate) -> Market:
    market = await get_owned_market(session, market_id, seller)
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(market, field, value)
    session.commit()
    session.refresh(market)
    return market


async def delete_market(session: Session, market_id: int, seller: User) -> None:
    market = await get_owned_market(session, market_id, seller)
    session.delete(market)
    session.commit()
