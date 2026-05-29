from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from account.models import User
from account.views import get_current_user
from database import get_session
from delivery.models import Address
from delivery.schemas import AddressCreate, AddressOut
from delivery.views import DELIVERY_OPTIONS, create_address, delete_address, list_addresses, update_address

router = APIRouter(prefix="/delivery", tags=["delivery"])


@router.get("/addresses", response_model=list[AddressOut])
async def addresses(
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> list[Address]:
    return await list_addresses(session, user)


@router.post("/addresses", response_model=AddressOut, status_code=status.HTTP_201_CREATED)
async def add_address(
    payload: AddressCreate,
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> Address:
    return await create_address(session, user, payload)


@router.put("/addresses/{address_id}", response_model=AddressOut)
async def edit_address(
    address_id: int,
    payload: AddressCreate,
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> Address:
    return await update_address(session, address_id, user, payload)


@router.delete("/addresses/{address_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_address(
    address_id: int,
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> Response:
    await delete_address(session, address_id, user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/options")
async def delivery_options() -> list[dict[str, int | str]]:
    return DELIVERY_OPTIONS
