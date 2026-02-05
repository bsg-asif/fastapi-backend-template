from typing import Annotated, List

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.user import UserCreate, UserLogin, UserRead, UserUpdate
from app.services.user import UserAuthService
from core.config import settings
from core.constants import constants

user_service = UserAuthService()

router = APIRouter(prefix="/users", tags=["Users"])
auth_router = APIRouter(prefix="/auth", tags=["Auth"])


def get_current_user(request: Request, db: Session = Depends(get_db)) -> UserRead:
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Access token missing")
    user = user_service.get_current_user(db, token)
    return UserRead.model_validate(user)


CurrentUser = Annotated[UserRead, Depends(get_current_user)]


@auth_router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register_user(payload: UserCreate, db: Session = Depends(get_db)) -> UserRead:
    user = user_service.register_user(db, payload)
    return UserRead.model_validate(user)


@auth_router.post("/login", response_model=UserRead)
def login_user(payload: UserLogin, response: Response, db: Session = Depends(get_db)) -> UserRead:
    login_result = user_service.login(db, payload)
    access_token = login_result["access_token"]

    cookie_secure = settings.APP_ENV == constants.APP_EXECUTION_ENV["PRODUCTION"]
    max_age = user_service.access_token_expire_minutes * 60

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=cookie_secure,
        samesite="lax",
        max_age=max_age,
    )

    return UserRead.model_validate(login_result["user"])


@auth_router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout_user(response: Response) -> None:
    response.delete_cookie("access_token")


@auth_router.get("/me", response_model=UserRead)
def read_current_user(current_user: CurrentUser) -> UserRead:
    return current_user


@router.get("/", response_model=List[UserRead])
def list_users(
    current_user: CurrentUser,
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
) -> List[UserRead]:
    users = user_service.list_users(db, skip=skip, limit=limit)
    return [UserRead.model_validate(user) for user in users]


@router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(
    current_user: CurrentUser,
    payload: UserCreate,
    db: Session = Depends(get_db)
) -> UserRead:
    user = user_service.register_user(db, payload)
    return UserRead.model_validate(user)


@router.get("/{user_id}", response_model=UserRead)
def get_user(current_user: CurrentUser, user_id: int, db: Session = Depends(get_db)) -> UserRead:
    user = user_service.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return UserRead.model_validate(user)


@router.put("/{user_id}", response_model=UserRead)
def update_user(
    current_user: CurrentUser,
    user_id: int,
    payload: UserUpdate,
    db: Session = Depends(get_db)
) -> UserRead:
    if current_user.id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this user")
    updated_user = user_service.update_user(db, user_id, payload)
    return UserRead.model_validate(updated_user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(current_user: CurrentUser, user_id: int, db: Session = Depends(get_db)) -> None:
    if current_user.id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this user")
    user_service.delete_user(db, user_id)
