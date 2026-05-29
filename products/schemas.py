from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from products.models import DiscountScope


class ProductImageIn(BaseModel):
    image_url: str = Field(min_length=1, max_length=1000)
    alt_text: str = Field(default="", max_length=255)
    sort_order: int = Field(default=0, ge=0)
    is_primary: bool = False


class ProductImageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    product_id: int
    image_url: str
    alt_text: str
    sort_order: int
    is_primary: bool


class ProductVariantIn(BaseModel):
    sku: str = Field(min_length=1, max_length=120)
    title: str = Field(min_length=1, max_length=255)
    option1_name: str = Field(default="", max_length=80)
    option1_value: str = Field(default="", max_length=120)
    option2_name: str = Field(default="", max_length=80)
    option2_value: str = Field(default="", max_length=120)
    option3_name: str = Field(default="", max_length=80)
    option3_value: str = Field(default="", max_length=120)
    price_delta: Decimal = Field(default=Decimal("0"), max_digits=10, decimal_places=2)
    stock_count: int = Field(default=0, ge=0)
    image_url: str = Field(default="", max_length=1000)
    weight_kg: float | None = None
    is_active: bool = True


class ProductVariantUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    option1_name: str | None = Field(default=None, max_length=80)
    option1_value: str | None = Field(default=None, max_length=120)
    option2_name: str | None = Field(default=None, max_length=80)
    option2_value: str | None = Field(default=None, max_length=120)
    option3_name: str | None = Field(default=None, max_length=80)
    option3_value: str | None = Field(default=None, max_length=120)
    price_delta: Decimal | None = Field(default=None, max_digits=10, decimal_places=2)
    stock_count: int | None = Field(default=None, ge=0)
    image_url: str | None = Field(default=None, max_length=1000)
    weight_kg: float | None = None
    is_active: bool | None = None


class ProductVariantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    product_id: int
    sku: str
    title: str
    option1_name: str
    option1_value: str
    option2_name: str
    option2_value: str
    option3_name: str
    option3_value: str
    price_delta: Decimal
    stock_count: int
    image_url: str
    weight_kg: float | None
    is_active: bool


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    description: str = Field(default="", max_length=20000)
    short_description: str = Field(default="", max_length=500)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    compare_at_price: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    stock_count: int = Field(ge=0)
    sku: str = Field(default="", max_length=120)
    barcode: str = Field(default="", max_length=120)
    weight_kg: float | None = None
    category: str | None = Field(default=None, min_length=1, max_length=120)
    category_id: int | None = Field(default=None, gt=0)
    brand: str = Field(default="", max_length=120)
    tags: str = Field(default="", max_length=500)
    market_id: int = Field(gt=0)
    is_active: bool = True
    is_featured: bool = False
    images: list[ProductImageIn] = Field(default_factory=list)
    variants: list[ProductVariantIn] = Field(default_factory=list)


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=255)
    description: str | None = Field(default=None, max_length=20000)
    short_description: str | None = Field(default=None, max_length=500)
    price: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    compare_at_price: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    stock_count: int | None = Field(default=None, ge=0)
    sku: str | None = Field(default=None, max_length=120)
    barcode: str | None = Field(default=None, max_length=120)
    weight_kg: float | None = None
    category: str | None = Field(default=None, min_length=1, max_length=120)
    category_id: int | None = Field(default=None, gt=0)
    brand: str | None = Field(default=None, max_length=120)
    tags: str | None = Field(default=None, max_length=500)
    is_active: bool | None = None
    is_featured: bool | None = None


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    short_description: str
    price: Decimal
    compare_at_price: Decimal | None
    stock_count: int
    sku: str
    barcode: str
    weight_kg: float | None
    category: str
    category_id: int | None
    brand: str
    tags: str
    market_id: int
    is_active: bool
    is_featured: bool
    average_rating: float
    total_reviews: int
    total_sold: int
    created_at: datetime
    updated_at: datetime
    images: list[ProductImageOut]
    variants: list[ProductVariantOut]


class DiscountCreate(BaseModel):
    scope: DiscountScope
    percent: Decimal = Field(gt=0, le=100, max_digits=5, decimal_places=2)
    starts_at: datetime
    ends_at: datetime
    product_id: int | None = Field(default=None, gt=0)
    category_id: int | None = Field(default=None, gt=0)


class DiscountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    market_id: int
    product_id: int | None
    category_id: int | None
    scope: DiscountScope
    percent: Decimal
    starts_at: datetime
    ends_at: datetime
    is_active: bool


class ProductRecommendationOut(BaseModel):
    product: ProductOut
    score: float
    reasons: list[str]
