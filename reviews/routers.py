from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from account.models import User
from account.views import get_current_user
from database import get_session
from reviews.models import Review
from reviews.schemas import ReviewCreate, ReviewOut
from reviews.views import create_review, delete_review, list_product_reviews

router = APIRouter(prefix="/reviews", tags=["reviews"])


@router.post("", response_model=ReviewOut, status_code=status.HTTP_201_CREATED)
async def create_review_endpoint(
    payload: ReviewCreate,
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> Review:
    return await create_review(session, user, payload)


@router.get("/product/{product_id}", response_model=list[ReviewOut])
async def product_reviews(product_id: int, session: Annotated[Session, Depends(get_session)]) -> list[Review]:
    return await list_product_reviews(session, product_id)


@router.delete("/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_review_endpoint(
    review_id: int,
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> Response:
    await delete_review(session, user, review_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
