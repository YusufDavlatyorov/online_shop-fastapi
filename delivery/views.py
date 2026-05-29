from fastapi import HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from account.models import User
from delivery.models import Address
from delivery.schemas import AddressCreate

DELIVERY_OPTIONS = [
    {"code": "standard", "name": "Standard delivery", "estimated_days": 5, "price": "4.99"},
    {"code": "express", "name": "Express delivery", "estimated_days": 2, "price": "12.99"},
    {"code": "pickup", "name": "Pickup point", "estimated_days": 1, "price": "0.00"},
]


async def list_addresses(session: Session, user: User) -> list[Address]:
    result = session.execute(select(Address).where(Address.user_id == user.id).order_by(Address.id.desc()))
    return list(result.scalars().all())


async def create_address(session: Session, user: User, payload: AddressCreate) -> Address:
    if payload.is_default:
        session.execute(update(Address).where(Address.user_id == user.id).values(is_default=False))
    address = Address(user_id=user.id, **payload.model_dump())
    session.add(address)
    session.commit()
    session.refresh(address)
    return address


async def get_owned_address(session: Session, address_id: int, user: User) -> Address:
    result = session.execute(select(Address).where(Address.id == address_id, Address.user_id == user.id))
    address = result.scalar_one_or_none()
    if address is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Address not found")
    return address


async def update_address(session: Session, address_id: int, user: User, payload: AddressCreate) -> Address:
    address = await get_owned_address(session, address_id, user)
    if payload.is_default:
        session.execute(update(Address).where(Address.user_id == user.id).values(is_default=False))
    for field, value in payload.model_dump().items():
        setattr(address, field, value)
    session.commit()
    session.refresh(address)
    return address


async def delete_address(session: Session, address_id: int, user: User) -> None:
    address = await get_owned_address(session, address_id, user)
    session.delete(address)
    session.commit()
