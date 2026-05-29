import re
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^\w\s-]", "", value)
    value = re.sub(r"[\s_-]+", "-", value)
    return value.strip("-")


class MarketCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    slug: str | None = Field(default=None, min_length=2, max_length=255)
    description: str = Field(default="", max_length=10000)
    short_description: str = Field(default="", max_length=500)
    logo_url: str = Field(default="", max_length=1000)
    banner_url: str = Field(default="", max_length=1000)
    country: str = Field(default="", max_length=100)
    city: str = Field(default="", max_length=100)
    address: str = Field(default="", max_length=500)
    phone: str = Field(default="", max_length=50)
    email: str = Field(default="", max_length=255)
    website: str = Field(default="", max_length=500)
    return_policy: str = Field(default="", max_length=5000)
    shipping_policy: str = Field(default="", max_length=5000)

    @field_validator("slug", mode="before")
    @classmethod
    def auto_slug(cls, v: str | None, info) -> str:
        if v:
            return _slugify(v)
        # Will be set from name in view if still None
        return v  # type: ignore


class MarketUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=255)
    description: str | None = Field(default=None, max_length=10000)
    short_description: str | None = Field(default=None, max_length=500)
    logo_url: str | None = Field(default=None, max_length=1000)
    banner_url: str | None = Field(default=None, max_length=1000)
    country: str | None = Field(default=None, max_length=100)
    city: str | None = Field(default=None, max_length=100)
    address: str | None = Field(default=None, max_length=500)
    phone: str | None = Field(default=None, max_length=50)
    email: str | None = Field(default=None, max_length=255)
    website: str | None = Field(default=None, max_length=500)
    return_policy: str | None = Field(default=None, max_length=5000)
    shipping_policy: str | None = Field(default=None, max_length=5000)
    is_active: bool | None = None


class MarketOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    description: str
    short_description: str
    seller_id: int
    logo_url: str
    banner_url: str
    country: str
    city: str
    address: str
    phone: str
    email: str
    website: str
    average_rating: Decimal
    total_sales: int
    is_active: bool
    is_verified: bool
    return_policy: str
    shipping_policy: str
    created_at: datetime
    updated_at: datetime
