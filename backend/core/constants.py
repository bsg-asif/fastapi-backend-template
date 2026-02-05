from typing import Set

from pydantic_settings import BaseSettings


class Constants(BaseSettings):
    API_DOC_NAME: str = "api_docs.json"
    API_DOC_TITLE: str = "Template FastAPI Backend API Doc"
    API_VERSION: str = "v1"
    APP_EXECUTION_ENV: dict = {"PRODUCTION": "prod"}
    MIDDLEWARE_FOLDER_PATH: str = "app/middlewares"
    OPENAPI_PATHS: list = [["GET", "/docs"], ["GET", "/openapi.json"], ["GET", "/favicon.ico"]]

    PUBLIC_API_PATHS: list = [
        ["POST", "/api/v1/auth/login"],
        ["POST", "/api/user"],
        ["GET", "/api/v1/users/check-username"],
        ["GET", "/api/v1/users/public-profile"],
        ["POST", "/api/token"],
        ["POST", "/api/password-reset-request"],
        ["PUT", "/api/user/update-password"]
    ]


    PRESIGNED_URL_EXPIRATION: int = 3600

    TEST_EXECUTION: str = "test"

    ENCRYPTED_FOLDER_NAME: str = "encrypted"

    USER_ALLOWED_FIELDS:Set[str] = {
        "username",
        "full_name",
        "current_genai_level",
        "profile_img",
        "is_private_profile",
        "is_personal_info_public"
    }

    USER_RESTRICTED_FIELDS:Set[str] = {
        "email",
        "phone_number", 
        "address", 
        "country", 
        "linkedin_url", 
        "github_url",
        "additional_links",
        "cv_link"
    }

    IMAGE_CONFIG: dict = {
        "allowed_types": {
            "image/jpeg",
            "image/png",
            "image/webp",
            "image/svg+xml",
        },
        "max_size_mb": 5,
        "img_quality": 90,
        "img_format": "jpeg",
    }

    DEFAULT_COURSE_SUBCHAPTERS:str = "1.1.1"
    
    CV_FOLDER_NAME:str = "cv_data"


constants = Constants()


class ERROR_MESSAGES(BaseSettings):
    INTERNAL_SERVER_ERROR: str = "Internal server error"
    RESOURCE_NOT_FOUND: str = "Resource not Found"
    INVALID_COURSE_DATA:str = "Invalid course module/chapter/subchapter"

    INVALID_USER_EXCEPTION: dict = {
        "EMAIL_NOT_FOUND": "Email not found",
        "INVALID_USER_NAME_PASSWORD": "Invalid username or password",
        "USER_NOT_CONFIRMED": "User not confirmed",
        "PASSWORD_RESET_REQUIRED": "Password reset required",
        "EMAIL_MISSMATCHED": "Email mismatch",
        "USER_ALREADY_EXISTS": "Username already exists",
        "USER_OR_EMAIL_EXISTS":"Username or email already exists"
    }

    FILE_EXCEPTION: dict = {
        "INVALID_TYPE": "Invalid file type",
        "TOO_LARGE": "File too large",
        "FILE_MISSING": "No file uploaded",
        "CORRUPTED_FILE": "Corrupted image file",
        "ENCODE_ERROR": "Error encoding image",
    }

    DATABASE_EXCEPTION: dict = {
        "ALLREADY_ENROLLED_COURSE": "User is already enrolled in this course",
        "DB_INTEGRITY":"Database integrity error"
        
    }

    STRIPE_EXCEPTION:dict = {
        "INVOICE_NOT_FOUND": "Invoice ID not found",
        "INTENT_NOT_FOUND": "Intent ID not founded"
    }


error_messages = ERROR_MESSAGES()


class SUCCESS_MESSAGES(BaseSettings):
    PROFILE_IMAGE_UPLOAD_SUCCESS_MESSAGE: str = "Image uploaded successfully"
    LOGOUT_SUCCESS_MESSAGE: str = "Successfully logged out"
    COURSE_PROGRESSION_SUCCESS_MESSAGE:str = "Successfully course progression updated"
    
    FILE_UPLOAD_SUCCESS:str = "File uploaded successfully"
    FILE_DELETED_SUCCESS: str = "File deleted successfully"


success_messages = SUCCESS_MESSAGES()