from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import bcrypt
import jwt
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.db.crud import CRUDBase
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, UserRead, UserUpdate
from app.utils.exceptions import InvalidUserException
from core.config import settings


user_crud = CRUDBase(model=User)

class UserAuthService:
    """Service for handling user authentication, registration, and CRUD operations."""

    def __init__(self) -> None:
        self.secret_key = settings.SECRET_KEY
        self.algorithm = "HS256"
        self.access_token_expire_minutes = 30

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def hash_password(self, password: str) -> str:
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

    def create_access_token(self, data: Dict[str, Any]) -> str:
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)

    def verify_token(self, token: str) -> Dict[str, Any]:
        try:
            return jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
        except Exception:
            raise InvalidUserException("Invalid or expired token")
    # ------------------------------------------------------------------
    # Retrieval helpers
    # ------------------------------------------------------------------
    def get_user_by_email(self, db: Session, email: str) -> Optional[User]:
        return user_crud.get_by_field(db, User.email, email)

    def get_user_by_username(self, db: Session, username: str) -> Optional[User]:
        return user_crud.get_by_field(db, User.username, username)

    def get_user_by_id(self, db: Session, user_id: int) -> Optional[User]:
        return user_crud.get_by_field(db, User.id, user_id)

    def list_users(self, db: Session, skip: int = 0, limit: int = 100) -> List[User]:
        return user_crud.get_multi(db, skip=skip, limit=limit)

    # ------------------------------------------------------------------
    # Auth & CRUD operations
    # ------------------------------------------------------------------
    def register_user(self, db: Session, user_in: UserCreate) -> User:
        if self.get_user_by_email(db, user_in.email) or self.get_user_by_username(db, user_in.username):
            raise InvalidUserException("User or email already exists")

        user = User(
            email=user_in.email,
            username=user_in.username,
            hashed_password=self.hash_password(user_in.password),
            is_active=user_in.is_active,
        )

        user = user_crud.create(db, obj_in=user)
        return user

    def authenticate_user(self, db: Session, email: str, password: str) -> User:
        user = self.get_user_by_email(db, email)
        if not user:
            raise InvalidUserException("Email not found")

        if not self.verify_password(password, user.hashed_password):
            raise InvalidUserException("Invalid email or password")
            
        return user

    def login(self, db: Session, credentials: UserLogin) -> Dict[str, Any]:
        user = self.authenticate_user(db, credentials.email, credentials.password)
        access_token = self.create_access_token({"sub": user.email, "user_id": user.id})
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": UserRead.model_validate(user).model_dump(),
        }

    def get_current_user(self, db: Session, token: str) -> User:
        payload = self.verify_token(token)
        email = payload.get("sub")
        if not email:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
            )

        user = self.get_user_by_email(db, email)
        if not user:
            raise InvalidUserException("User not found")
        return user

    def update_user(self, db: Session, user_id: int, updates: UserUpdate) -> User:
        user = self.get_user_by_id(db, user_id)
        if not user:
            raise InvalidUserException("User not found")

        if updates.email and updates.email != user.email:
            if self.get_user_by_email(db, updates.email):
                raise InvalidUserException("User or email already exists")
                  
            user.email = updates.email

        if updates.username and updates.username != user.username:
            if self.get_user_by_username(db, updates.username):
                raise InvalidUserException("User already exists")
            user.username = updates.username

        if updates.password:
            user.hashed_password = self.hash_password(updates.password)

        if updates.is_active is not None:
            user.is_active = updates.is_active

        user = user_crud.update(db, obj_in=user)
        return user

    def delete_user(self, db: Session, user_id: int) -> None:
        user = self.get_user_by_id(db, user_id)
        if not user:
            raise InvalidUserException("User not found")
        user_crud.remove(db, id=user_id)

    def change_password(self, db: Session, user_id: int, old_password: str, new_password: str) -> None:
        user = self.get_user_by_id(db, user_id)
        if not user:
            raise InvalidUserException("User not found")

        if not self.verify_password(old_password, user.hashed_password):
            raise InvalidUserException("Invalid username or password")

        user.hashed_password = self.hash_password(new_password)
        user_crud.update(db, obj_in=user)

    def reset_password(self, db: Session, email: str, new_password: str) -> None:
        user = self.get_user_by_email(db, email)
        if not user:
            raise InvalidUserException("Email not found")
                
        user.hashed_password = self.hash_password(new_password)
        user_crud.update(db, obj_in=user)