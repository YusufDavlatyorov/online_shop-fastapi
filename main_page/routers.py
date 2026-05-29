from decimal import Decimal
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from database import get_session
from main_page.schemas import FilterResponse, MainProductQuery, ProductListResponse
from main_page.views import get_filter_options, list_main_products

router = APIRouter(prefix="/main", tags=["main"])


def build_query(
    query: Annotated[str | None, Query(max_length=255)] = None,
    category: Annotated[str | None, Query(max_length=120)] = None,
    brand: Annotated[str | None, Query(max_length=120)] = None,
    min_price: Annotated[Decimal | None, Query(ge=0)] = None,
    max_price: Annotated[Decimal | None, Query(ge=0)] = None,
    sort: Annotated[Literal["newest", "price_asc", "price_desc", "name_asc"], Query()] = "newest",
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    market_id: Annotated[int | None, Query(gt=0)] = None,
) -> MainProductQuery:
    return MainProductQuery(
        query=query,
        category=category,
        brand=brand,
        min_price=min_price,
        max_price=max_price,
        sort=sort,
        page=page,
        page_size=page_size,
        market_id=market_id,
    )


@router.get("/products", response_model=ProductListResponse)
async def main_products(
    session: Annotated[Session, Depends(get_session)],
    query: Annotated[MainProductQuery, Depends(build_query)],
) -> ProductListResponse:
    products, total = await list_main_products(session, query)
    return ProductListResponse(items=products, page=query.page, page_size=query.page_size, total=total)


@router.get("/search", response_model=ProductListResponse)
async def main_search(
    session: Annotated[Session, Depends(get_session)],
    query: Annotated[MainProductQuery, Depends(build_query)],
) -> ProductListResponse:
    products, total = await list_main_products(session, query)
    return ProductListResponse(items=products, page=query.page, page_size=query.page_size, total=total)


@router.get("/filters", response_model=FilterResponse)
async def filters(session: Annotated[Session, Depends(get_session)]) -> FilterResponse:
    return await get_filter_options(session)
