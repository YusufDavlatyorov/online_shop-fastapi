from enum import Enum

from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class UserRole(str, Enum):
    admin = "admin"
    seller = "seller"
    buyer = "buyer"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(default=UserRole.buyer, nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)

    account: Mapped["Account"] = relationship(back_populates="user", lazy="selectin", uselist=False)
    markets: Mapped[list["Market"]] = relationship(back_populates="seller", lazy="selectin")
    carts: Mapped[list["Cart"]] = relationship(back_populates="user", lazy="selectin")
    cart_items: Mapped[list["CartItem"]] = relationship(back_populates="user", lazy="selectin")
    orders: Mapped[list["Order"]] = relationship(back_populates="buyer", lazy="selectin")
    reviews: Mapped[list["Review"]] = relationship(back_populates="user", lazy="selectin")
    addresses: Mapped[list["Address"]] = relationship(back_populates="user", lazy="selectin")
    notifications: Mapped[list["Notification"]] = relationship(back_populates="user", lazy="selectin")


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    balance: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")

    user: Mapped["User"] = relationship(back_populates="account", lazy="selectin")
    payments: Mapped[list["Payment"]] = relationship(back_populates="account", lazy="selectin")
