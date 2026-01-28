from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import List, Optional
import bcrypt

from models.user import User
from schemas.user import UserCreate, UserUpdate, UserResponse, UserListResponse

router = APIRouter(prefix="/api/users", tags=["用户管理"])


def get_password_hash(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate):
    # 检查用户名是否已存在
    if await User.filter(username=user.username).exists():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )

    user_obj = await User.create(
        username=user.username,
        password_hash=get_password_hash(user.password),
        email=user.email,
        role=user.role
    )

    return await UserResponse.from_tortoise_orm(user_obj)


@router.get("/", response_model=UserListResponse)
async def get_users(
        skip: int = Query(0, ge=0),
        limit: int = Query(10, ge=1, le=100),
        username: Optional[str] = None,
        role: Optional[str] = None,
        is_active: Optional[bool] = None
):
    query = User.all()

    if username:
        query = query.filter(username__icontains=username)
    if role:
        query = query.filter(role=role)
    if is_active is not None:
        query = query.filter(is_active=is_active)

    total = await query.count()
    users = await query.offset(skip).limit(limit).order_by("-created_at")

    return {
        "total": total,
        "users": [await UserResponse.from_tortoise_orm(u) for u in users]
    }


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    user = await User.get_or_none(id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    return await UserResponse.from_tortoise_orm(user)


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user_update: UserUpdate):
    user = await User.get_or_none(id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    update_data = user_update.dict(exclude_unset=True)
    if update_data:
        await user.update_from_dict(update_data)
        await user.save()

    return await UserResponse.from_tortoise_orm(user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int):
    user = await User.get_or_none(id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    # 不允许删除自己
    # 在实际应用中，您可能需要从token中获取当前用户ID
    # current_user_id = ...
    # if user_id == current_user_id:
    #     raise HTTPException(
    #         status_code=status.HTTP_400_BAD_REQUEST,
    #         detail="不能删除自己的账户"
    #     )

    await user.delete()
    return None