from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from account.models import UserRole
from account.permissions import RoleChecker
from categories.models import Category, CategoryField
from categories.schemas import CategoryCreate, CategoryFieldCreate, CategoryFieldOut, CategoryOut, CategoryUpdate
from categories.views import (
    create_category,
    create_category_field,
    delete_category,
    get_category,
    list_categories,
    list_category_fields,
    update_category,
)
from database import get_session

router = APIRouter(prefix="/categories", tags=["categories"])
admin_required = RoleChecker([UserRole.admin])


@router.post("", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
async def create_category_endpoint(
    payload: CategoryCreate,
    session: Annotated[Session, Depends(get_session)],
    _: Annotated[object, Depends(admin_required)],
) -> Category:
    return await create_category(session, payload)


@router.get("", response_model=list[CategoryOut])
async def list_categories_endpoint(
    session: Annotated[Session, Depends(get_session)],
    include_inactive: Annotated[bool, Query()] = False,
) -> list[Category]:
    return await list_categories(session, include_inactive)


@router.get("/{category_id}", response_model=CategoryOut)
async def get_category_endpoint(category_id: int, session: Annotated[Session, Depends(get_session)]) -> Category:
    return await get_category(session, category_id)


@router.post("/{category_id}/fields", response_model=CategoryFieldOut, status_code=status.HTTP_201_CREATED)
async def create_category_field_endpoint(
    category_id: int,
    payload: CategoryFieldCreate,
    session: Annotated[Session, Depends(get_session)],
    _: Annotated[object, Depends(admin_required)],
) -> CategoryField:
    return await create_category_field(session, category_id, payload)


@router.get("/{category_id}/fields", response_model=list[CategoryFieldOut])
async def list_category_fields_endpoint(
    category_id: int,
    session: Annotated[Session, Depends(get_session)],
) -> list[CategoryField]:
    return await list_category_fields(session, category_id)


@router.patch("/{category_id}", response_model=CategoryOut)
async def update_category_endpoint(
    category_id: int,
    payload: CategoryUpdate,
    session: Annotated[Session, Depends(get_session)],
    _: Annotated[object, Depends(admin_required)],
) -> Category:
    return await update_category(session, category_id, payload)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category_endpoint(
    category_id: int,
    session: Annotated[Session, Depends(get_session)],
    _: Annotated[object, Depends(admin_required)],
) -> Response:
    await delete_category(session, category_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
