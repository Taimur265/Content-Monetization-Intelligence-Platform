from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_password_hash
from app.api.deps import get_current_active_user
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate

router = APIRouter()


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_active_user)):
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    # Update fields
    update_data = user_update.model_dump(exclude_unset=True)

    if "password" in update_data:
        update_data["hashed_password"] = get_password_hash(update_data.pop("password"))

    for field, value in update_data.items():
        setattr(current_user, field, value)

    db.commit()
    db.refresh(current_user)
    return current_user


@router.post("/connect/youtube")
async def connect_youtube(
    credentials: dict,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    current_user.youtube_credentials = credentials
    db.commit()
    return {"message": "YouTube connected successfully"}


@router.post("/connect/tiktok")
async def connect_tiktok(
    credentials: dict,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    current_user.tiktok_credentials = credentials
    db.commit()
    return {"message": "TikTok connected successfully"}
