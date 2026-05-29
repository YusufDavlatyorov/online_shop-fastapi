from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from account.models import User, UserRole
from account.permissions import RoleChecker
from database import get_session
from products.models import Product, ProductImage, ProductVariant
from products.schemas import (
    DiscountCreate, DiscountOut, ProductCreate, ProductImageIn, ProductImageOut,
    ProductOut, ProductRecommendationOut, ProductUpdate, ProductVariantIn,
    ProductVariantOut, ProductVariantUpdate,
)
from products.views import (
    add_product_image, add_product_variant, create_discount, create_product, delete_product,
    delete_product_image, delete_product_variant, get_product, list_products,
    list_market_discounts, recommend_home_products, recommend_similar_products,
    track_product_view, update_product, update_product_variant,
)

router = APIRouter(prefix="/products", tags=["products"])
seller_required = RoleChecker([UserRole.seller, UserRole.admin])


@router.post("", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
async def create_product_endpoint(
    payload: ProductCreate,
    session: Annotated[Session, Depends(get_session)],
    seller: Annotated[User, Depends(seller_required)],
) -> Product:
    return await create_product(session, seller, payload)


@router.get("", response_model=list[ProductOut])
async def list_products_endpoint(
    session: Annotated[Session, Depends(get_session)],
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
    market_id: int | None = Query(default=None),
    active_only: bool = Query(default=True),
) -> list[Product]:
    return await list_products(session, limit, offset, market_id, active_only)


@router.get("/recommendations", response_model=list[ProductRecommendationOut])
async def public_recommendations(
    session: Annotated[Session, Depends(get_session)],
    limit: Annotated[int, Query(ge=1, le=50)] = 12,
) -> list[dict]:
    return [
        {"product": product, "score": score, "reasons": reasons}
        for product, score, reasons in await recommend_home_products(session, None, limit)
    ]


@router.get("/me/recommendations", response_model=list[ProductRecommendationOut])
async def personalized_recommendations(
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(RoleChecker([UserRole.buyer, UserRole.seller, UserRole.admin]))],
    limit: Annotated[int, Query(ge=1, le=50)] = 12,
) -> list[dict]:
    return [
        {"product": product, "score": score, "reasons": reasons}
        for product, score, reasons in await recommend_home_products(session, user, limit)
    ]


@router.get("/{product_id}", response_model=ProductOut)
async def get_product_endpoint(product_id: int, session: Annotated[Session, Depends(get_session)]) -> Product:
    product = await get_product(session, product_id)
    await track_product_view(session, product_id)
    return product


@router.get("/{product_id}/similar", response_model=list[ProductRecommendationOut])
async def similar_products(
    product_id: int,
    session: Annotated[Session, Depends(get_session)],
    limit: Annotated[int, Query(ge=1, le=50)] = 8,
) -> list[dict]:
    return [
        {"product": product, "score": score, "reasons": reasons}
        for product, score, reasons in await recommend_similar_products(session, product_id, limit)
    ]


@router.patch("/{product_id}", response_model=ProductOut)
async def update_product_endpoint(
    product_id: int,
    payload: ProductUpdate,
    session: Annotated[Session, Depends(get_session)],
    seller: Annotated[User, Depends(seller_required)],
) -> Product:
    return await update_product(session, product_id, seller, payload)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product_endpoint(
    product_id: int,
    session: Annotated[Session, Depends(get_session)],
    seller: Annotated[User, Depends(seller_required)],
) -> Response:
    await delete_product(session, product_id, seller)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ─── Images ───────────────────────────────────────────────────────────────────

@router.post("/{product_id}/images", response_model=ProductImageOut, status_code=status.HTTP_201_CREATED)
async def add_image_endpoint(
    product_id: int,
    payload: ProductImageIn,
    session: Annotated[Session, Depends(get_session)],
    seller: Annotated[User, Depends(seller_required)],
) -> ProductImage:
    return await add_product_image(session, product_id, seller, payload)


@router.delete("/{product_id}/images/{image_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_image_endpoint(
    product_id: int,
    image_id: int,
    session: Annotated[Session, Depends(get_session)],
    seller: Annotated[User, Depends(seller_required)],
) -> Response:
    await delete_product_image(session, product_id, image_id, seller)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ─── Variants ─────────────────────────────────────────────────────────────────

@router.post("/{product_id}/variants", response_model=ProductVariantOut, status_code=status.HTTP_201_CREATED)
async def add_variant_endpoint(
    product_id: int,
    payload: ProductVariantIn,
    session: Annotated[Session, Depends(get_session)],
    seller: Annotated[User, Depends(seller_required)],
) -> ProductVariant:
    return await add_product_variant(session, product_id, seller, payload)


@router.patch("/{product_id}/variants/{variant_id}", response_model=ProductVariantOut)
async def update_variant_endpoint(
    product_id: int,
    variant_id: int,
    payload: ProductVariantUpdate,
    session: Annotated[Session, Depends(get_session)],
    seller: Annotated[User, Depends(seller_required)],
) -> ProductVariant:
    return await update_product_variant(session, product_id, variant_id, seller, payload)


@router.delete("/{product_id}/variants/{variant_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_variant_endpoint(
    product_id: int,
    variant_id: int,
    session: Annotated[Session, Depends(get_session)],
    seller: Annotated[User, Depends(seller_required)],
) -> Response:
    await delete_product_variant(session, product_id, variant_id, seller)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/markets/{market_id}/discounts", response_model=DiscountOut, status_code=status.HTTP_201_CREATED)
async def create_discount_endpoint(
    market_id: int,
    payload: DiscountCreate,
    session: Annotated[Session, Depends(get_session)],
    seller: Annotated[User, Depends(seller_required)],
):
    return await create_discount(session, market_id, seller, payload)


@router.get("/markets/{market_id}/discounts", response_model=list[DiscountOut])
async def list_discounts_endpoint(
    market_id: int,
    session: Annotated[Session, Depends(get_session)],
    seller: Annotated[User, Depends(seller_required)],
):
    return await list_market_discounts(session, market_id, seller)
