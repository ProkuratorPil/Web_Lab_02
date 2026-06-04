from fastapi import APIRouter, Depends, HTTPException, status
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.schemas.user import (
    UserCreate, UserUpdate, UserResponse,
    PaginationParams, PaginatedResponse
)
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"])


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание нового пользователя",
)
async def create_user(
    user_data: UserCreate,
    session: AsyncSession = Depends(get_session),
):
    service = UserService(session)
    return await service.create(user_data)


@router.get(
    "/",
    response_model=PaginatedResponse,
    summary="Получение списка пользователей",
)
async def get_users(
    pagination: PaginationParams = Depends(),
    session: AsyncSession = Depends(get_session),
):
    service = UserService(session)
    users, total = await service.get_all_active(pagination)
    total_pages = (total + pagination.limit - 1) // pagination.limit
    return {
        "data": users,
        "meta": {
            "total": total,
            "page": pagination.page,
            "limit": pagination.limit,
            "totalPages": total_pages,
        }
    }


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Получение пользователя по ID",
)
async def get_user(
    user_id: UUID,
    session: AsyncSession = Depends(get_session),
):
    service = UserService(session)
    user = await service.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    return user


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Полное обновление пользователя",
)
async def update_user_full(
    user_id: UUID,
    user_data: UserUpdate,
    session: AsyncSession = Depends(get_session),
):
    service = UserService(session)
    user = await service.update(user_id, user_data, partial=False)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    return user


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="Частичное обновление пользователя",
)
async def update_user_partial(
    user_id: UUID,
    user_data: UserUpdate,
    session: AsyncSession = Depends(get_session),
):
    service = UserService(session)
    user = await service.update(user_id, user_data, partial=True)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    return user


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Мягкое удаление пользователя (Soft Delete)",
)
async def delete_user(
    user_id: UUID,
    session: AsyncSession = Depends(get_session),
):
    service = UserService(session)
    deleted = await service.delete(user_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    return None