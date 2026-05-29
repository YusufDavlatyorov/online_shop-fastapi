from decimal import Decimal
from datetime import datetime

from enum import Enum

from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class DiscountScope(str, Enum):
    product = "product"
    category = "category"
    store = "store"


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    short_description: Mapped[str] = mapped_column(String(500), nullable=False, default="")
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    compare_at_price: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    stock_count: Mapped[int] = mapped_column(nullable=False, default=0)
    sku: Mapped[str] = mapped_column(String(120), nullable=False, default="", index=True)
    barcode: Mapped[str] = mapped_column(String(120), nullable=False, default="")
    weight_kg: Mapped[float | None] = mapped_column(Numeric(8, 3), nullable=True)
    category: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id", ondelete="SET NULL"), nullable=True, index=True)
    brand: Mapped[str] = mapped_column(String(120), nullable=False, default="", index=True)
    tags: Mapped[str] = mapped_column(String(500), nullable=False, default="")  # comma-separated
    market_id: Mapped[int] = mapped_column(ForeignKey("markets.id", ondelete="CASCADE"), nullable=False, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_featured: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    average_rating: Mapped[float] = mapped_column(Numeric(3, 2), nullable=False, default=0)
    total_reviews: Mapped[int] = mapped_column(nullable=False, default=0)
    total_sold: Mapped[int] = mapped_column(nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    market: Mapped["Market"] = relationship(back_populates="products", lazy="selectin")
    category_ref: Mapped["Category"] = relationship(back_populates="products", lazy="selectin")
    images: Mapped[list["ProductImage"]] = relationship(back_populates="product", cascade="all, delete-orphan", lazy="selectin", order_by="ProductImage.sort_order")
    variants: Mapped[list["ProductVariant"]] = relationship(back_populates="product", cascade="all, delete-orphan", lazy="selectin")
    cart_items: Mapped[list["CartItem"]] = relationship(back_populates="product", lazy="selectin")
    reviews: Mapped[list["Review"]] = relationship(back_populates="product", lazy="selectin")
    views: Mapped[list["ProductView"]] = relationship(back_populates="product", lazy="selectin")


class ProductImage(Base):
    __tablename__ = "product_images"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    image_url: Mapped[str] = mapped_column(String(1000), nullable=False)
    alt_text: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    sort_order: Mapped[int] = mapped_column(nullable=False, default=0)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    product: Mapped["Product"] = relationship(back_populates="images", lazy="selectin")


class ProductVariant(Base):
    __tablename__ = "product_variants"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    sku: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    option1_name: Mapped[str] = mapped_column(String(80), nullable=False, default="")   # e.g. "Color"
    option1_value: Mapped[str] = mapped_column(String(120), nullable=False, default="") # e.g. "Red"
    option2_name: Mapped[str] = mapped_column(String(80), nullable=False, default="")   # e.g. "Size"
    option2_value: Mapped[str] = mapped_column(String(120), nullable=False, default="") # e.g. "M"
    option3_name: Mapped[str] = mapped_column(String(80), nullable=False, default="")
    option3_value: Mapped[str] = mapped_column(String(120), nullable=False, default="")
    price_delta: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    stock_count: Mapped[int] = mapped_column(nullable=False, default=0)
    image_url: Mapped[str] = mapped_column(String(1000), nullable=False, default="")
    weight_kg: Mapped[float | None] = mapped_column(Numeric(8, 3), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    product: Mapped["Product"] = relationship(back_populates="variants", lazy="selectin")


class Discount(Base):
    __tablename__ = "discounts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    market_id: Mapped[int] = mapped_column(ForeignKey("markets.id", ondelete="CASCADE"), nullable=False, index=True)
    product_id: Mapped[int | None] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), nullable=True, index=True)
    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id", ondelete="CASCADE"), nullable=True, index=True)
    scope: Mapped[DiscountScope] = mapped_column(String(20), nullable=False)
    percent: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ends_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    market: Mapped["Market"] = relationship(lazy="selectin")
    product: Mapped["Product"] = relationship(lazy="selectin")
    category_ref: Mapped["Category"] = relationship(lazy="selectin")


class ProductView(Base):
    __tablename__ = "product_views"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    product: Mapped["Product"] = relationship(back_populates="views", lazy="selectin")
    user: Mapped["User"] = relationship(lazy="selectin")
