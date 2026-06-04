from uuid import UUID
from typing import Optional, Tuple, List
from fastapi import HTTPException, status
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.user import (
    UserCreate, UserUpdate, UserResponse, PaginationParams
)
from app.crud import user as user_crud
from app.models.user import User

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


class UserService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, data: UserCreate) -> UserResponse:
        # Check unique username
        existing = await user_crud.get_user_by_username(
            self.session, data.username
        )
        if existing and existing.deleted_at is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Пользователь с таким username уже существует"
            )

        # Check unique email
        existing = await user_crud.get_user_by_email(
            self.session, data.email
        )
        if existing and existing.deleted_at is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Пользователь с таким email уже существует"
            )

        hashed_password = pwd_context.hash(data.password)
        user_dict = data.model_dump()
        user_dict['hashed_password'] = hashed_password
        del user_dict['password']

        user = await user_crud.create_user(self.session, user_dict)
        return UserResponse.model_validate(user)

    async def get_all_active(
        self, pagination: PaginationParams
    ) -> Tuple[List[UserResponse], int]:
        offset = (pagination.page - 1) * pagination.limit
        users, total = await user_crud.get_users(
            self.session, skip=offset, limit=pagination.limit
        )
        return [UserResponse.model_validate(u) for u in users], total

    async def get_by_id(self, user_id: UUID) -> Optional[UserResponse]:
        user = await user_crud.get_user_by_id(self.session, user_id)
        if not user:
            return None
        return UserResponse.model_validate(user)

    async def update(
        self, user_id: UUID, data: UserUpdate, partial: bool = False
    ) -> Optional[UserResponse]:
        user = await user_crud.get_user_by_id(self.session, user_id)
        if not user:
            return None

        update_data = data.model_dump(exclude_unset=partial)
        update_data = {k: v for k, v in update_data.items() if v is not None}

        if 'password' in update_data and update_data['password'] is not None:
            update_data['hashed_password'] = pwd_context.hash(
                update_data.pop('password')
            )

        updated_user = await user_crud.update_user(
            self.session, user_id, update_data
        )
        if not updated_user:
            return None
        return UserResponse.model_validate(updated_user)

    async def delete(self, user_id: UUID) -> bool:
        user = await user_crud.get_user_by_id(self.session, user_id)
        if not user:
            return False
        return await user_crud.soft_delete_user(self.session, user_id)