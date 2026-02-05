import os
from typing import List, Optional

from dotenv import load_dotenv
from pydantic import ConfigDict
from pydantic_settings import BaseSettings

if not os.getenv('SQLALCHEMY_DATABASE_URI'):
    load_dotenv()

class Settings(BaseSettings):
    model_config = ConfigDict(case_sensitive=True)

    PROJECT_NAME: str = "Template FastAPI Backend"
    APP_ENV: str = os.environ['APP_ENV']
    HOST_NAME: str = os.environ['HOST_NAME']
    ALGORITHM: str = "RS256"
    SECRET_KEY: str = os.environ['SECRET_KEY']
    #ALLOWED ORIGINS
    ALLOWED_ORIGINS:List[str] = os.environ['ALLOWED_ORIGINS']

    # DB
    SQLALCHEMY_DATABASE_URI: Optional[str] = os.environ['SQLALCHEMY_DATABASE_URI']

    OPENAI_API_KEY: Optional[str] = os.environ['OPENAI_API_KEY']

settings = Settings()
