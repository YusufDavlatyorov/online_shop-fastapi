from decimal import Decimal

from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session

from categories.models import Category
from main_page.schemas import FilterResponse, MainProductQuery
from products.models import Product


def apply_product_filters(statement: Select[tuple[Product]], query: MainProductQuery) -> Select[tuple[Product]]:
    if query.query:
        text = f"%{query.query.strip()}%"
        statement = statement.where(or_(Product.name.ilike(text), Product.description.ilike(text), Product.brand.ilike(text)))
    if query.category:
        statement = statement.where(Product.category == query.category)
    if query.brand:
        statement = statement.where(Product.brand == query.brand)
    if query.min_price is not None:
        statement = statement.where(Product.price >= query.min_price)
    if query.max_price is not None:
        statement = statement.where(Product.price <= query.max_price)
    if query.market_id is not None:
        statement = statement.where(Product.market_id == query.market_id)
    return statement


def apply_sorting(statement: Select[tuple[Product]], query: MainProductQuery) -> Select[tuple[Product]]:
    if query.sort == "price_asc":
        return statement.order_by(Product.price.asc(), Product.id.desc())
    if query.sort == "price_desc":
        return statement.order_by(Product.price.desc(), Product.id.desc())
    if query.sort == "name_asc":
        return statement.order_by(Product.name.asc(), Product.id.desc())
    return statement.order_by(Product.id.desc())


async def list_main_products(session: Session, query: MainProductQuery) -> tuple[list[Product], int]:
    base_statement = apply_product_filters(select(Product), query)
    total_statement = select(func.count()).select_from(base_statement.subquery())
    total_result = session.execute(total_statement)
    total = int(total_result.scalar_one())
    offset = (query.page - 1) * query.page_size
    product_statement = apply_sorting(base_statement, query).limit(query.page_size).offset(offset)
    result = session.execute(product_statement)
    return list(result.scalars().all()), total


async def get_filter_options(session: Session) -> FilterResponse:
    price_result = session.execute(select(func.min(Product.price), func.max(Product.price)))
    min_price, max_price = price_result.one()
    category_names_result = session.execute(select(Product.category).distinct())
    managed_categories_result = session.execute(
        select(Category.name).where(Category.is_active.is_(True)).order_by(Category.name.asc())
    )
    brands_result = session.execute(select(Product.brand).distinct().order_by(Product.brand.asc()))
    categories = sorted(
        {
            category
            for category in [*category_names_result.scalars().all(), *managed_categories_result.scalars().all()]
            if category
        }
    )
    return FilterResponse(
        min_price=Decimal(min_price) if min_price is not None else None,
        max_price=Decimal(max_price) if max_price is not None else None,
        categories=categories,
        brands=[brand for brand in brands_result.scalars().all() if brand],
    )
