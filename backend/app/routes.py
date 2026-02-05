from fastapi import APIRouter

from app.api.user import auth_router as user_auth_router
from app.api.user import router as user_router

router = APIRouter(prefix="/v1")

router.include_router(user_auth_router)
router.include_router(user_router)

