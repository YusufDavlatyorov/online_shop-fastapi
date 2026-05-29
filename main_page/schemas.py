from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from products.schemas import ProductOut


class FilterResponse(BaseModel):
    min_price: Decimal | None
    max_price: Decimal | None
    categories: list[str]
    brands: list[str]


class MainProductQuery(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    query: str | None = Field(default=None, max_length=255)
    category: str | None = Field(default=None, max_length=120)
    brand: str | None = Field(default=None, max_length=120)
    min_price: Decimal | None = Field(default=None, ge=0)
    max_price: Decimal | None = Field(default=None, ge=0)
    sort: Literal["newest", "price_asc", "price_desc", "name_asc"] = "newest"
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    market_id: int | None = Field(default=None, gt=0)


class ProductListResponse(BaseModel):
    items: list[ProductOut]
    page: int
    page_size: int
    total: int
