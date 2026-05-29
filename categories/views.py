import json
import re

from fastapi import HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from categories.models import Category, CategoryField
from categories.schemas import CategoryCreate, CategoryFieldCreate, CategoryUpdate


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.strip().lower()).strip("-")
    if not slug:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Category slug is invalid")
    return slug


async def ensure_unique_category(session: Session, name: str, slug: str, category_id: int | None = None) -> None:
    statement = select(Category).where(or_(Category.name == name, Category.slug == slug))
    if category_id is not None:
        statement = statement.where(Category.id != category_id)
    result = session.execute(statement)
    if result.scalar_one_or_none() is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category name or slug already exists")


async def create_category(session: Session, payload: CategoryCreate) -> Category:
    slug = slugify(payload.slug or payload.name)
    await ensure_unique_category(session, payload.name, slug)
    category = Category(
        name=payload.name,
        slug=slug,
        description=payload.description,
        is_active=payload.is_active,
    )
    session.add(category)
    session.flush()
    for field_payload in payload.fields:
        session.add(build_category_field(category.id, field_payload))
    session.commit()
    session.refresh(category)
    return category


async def list_categories(session: Session, include_inactive: bool = False) -> list[Category]:
    statement = select(Category).order_by(Category.name.asc())
    if not include_inactive:
        statement = statement.where(Category.is_active.is_(True))
    result = session.execute(statement)
    return list(result.scalars().all())


async def get_category(session: Session, category_id: int) -> Category:
    result = session.execute(select(Category).where(Category.id == category_id))
    category = result.scalar_one_or_none()
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    return category


async def get_active_category(session: Session, category_id: int) -> Category:
    category = await get_category(session, category_id)
    if not category.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category is inactive")
    return category


async def update_category(session: Session, category_id: int, payload: CategoryUpdate) -> Category:
    category = await get_category(session, category_id)
    updates = payload.model_dump(exclude_unset=True)
    new_name = updates.get("name", category.name)
    new_slug = slugify(updates.get("slug") or category.slug)
    if "name" in updates and "slug" not in updates:
        new_slug = slugify(new_name)
    await ensure_unique_category(session, new_name, new_slug, category.id)
    for field, value in updates.items():
        if field == "slug" and value is not None:
            value = slugify(value)
        setattr(category, field, value)
    category.slug = new_slug
    session.commit()
    session.refresh(category)
    return category


async def delete_category(session: Session, category_id: int) -> None:
    category = await get_category(session, category_id)
    session.delete(category)
    session.commit()


def build_category_field(category_id: int, payload: CategoryFieldCreate) -> CategoryField:
    return CategoryField(
        category_id=category_id,
        name=payload.name,
        slug=slugify(payload.slug or payload.name),
        field_type=payload.field_type,
        is_required=payload.is_required,
        options=json.dumps(payload.options),
    )


async def create_category_field(session: Session, category_id: int, payload: CategoryFieldCreate) -> CategoryField:
    await get_category(session, category_id)
    category_field = build_category_field(category_id, payload)
    session.add(category_field)
    session.commit()
    session.refresh(category_field)
    return category_field


async def list_category_fields(session: Session, category_id: int) -> list[CategoryField]:
    await get_category(session, category_id)
    result = session.execute(
        select(CategoryField).where(CategoryField.category_id == category_id).order_by(CategoryField.id.asc())
    )
    return list(result.scalars().all())
