from collections.abc import Sequence
from typing import Annotated

from fastapi import Depends, HTTPException, status

from account.models import User, UserRole
from account.views import get_current_user


class RoleChecker:
    def __init__(self, allowed_roles: Sequence[UserRole]) -> None:
        self.allowed_roles = list(allowed_roles)

    async def __call__(self, current_user: Annotated[User, Depends(get_current_user)]) -> User:
        if current_user.role not in self.allowed_roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        return current_user
