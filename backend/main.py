import pathlib

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from app.middlewares.auth import AuthMiddleware
from app.routes import router as api_router
from core.config import settings
from core.constants import constants

environment = settings.APP_ENV

is_prod = environment == constants.APP_EXECUTION_ENV['PRODUCTION']

app = FastAPI(
    docs_url=None if is_prod else "/docs",
    redoc_url=None if is_prod else "/redoc",
    openapi_url=None if is_prod else "/openapi.json"
)

cognito_auth_middleware = AuthMiddleware(app=app)

app.include_router(api_router)
app.middleware('http')(cognito_auth_middleware)
app.add_middleware(GZipMiddleware, minimum_size=1000)

origins = settings.ALLOWED_ORIGINS

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health-check", tags=["Health Check"])
async def health_check():
    return {"status": "ok"}


if __name__ == "__main__":
    cwd = pathlib.Path(__file__).parent.resolve()
    uvicorn.run("main:app", host="0.0.0.0", port=5000,  reload=True)
