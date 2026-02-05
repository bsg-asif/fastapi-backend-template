from typing import List
from fastapi import Request, status
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse

from core.config import settings
from core.constants import constants
from core.logging import logger


class AuthMiddleware:
    def __init__(self, app, open_endpoints: List[str] = None):
        self.open_endpoints = open_endpoints or []
        self.api_schema = get_openapi(
            title=constants.API_DOC_TITLE,
            version=constants.API_VERSION,
            routes=app.routes
        )

    async def __call__(self, request: Request, call_next):
        try:
            if request.method == "Options":
                return await call_next(request)
            if self.check_api_accessibility(request):
                return await call_next(request)

            token = request.cookies.get('access_token')
            if not token:
                return JSONResponse(status_code=status.HTTP_401_UNAUTHORIZED, content="Access token missing")
            
            response = self.cognito_client.get_user(AccessToken=token)

            user_attributes = response['UserAttributes']
            for attribute in user_attributes:
                if attribute['Name'] == 'sub':
                    request.app.state.user = attribute['Value']
                    logger.info(f"User: {request.app.state.user}")

        except Exception:
            return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content="Internal server error")
        return await call_next(request)
        
    
    def check_api_accessibility(self, request):
        api_path = request.url.path
        method = request.method

        if settings.APP_ENV not in constants.APP_EXECUTION_ENV['PRODUCTION'] and [method, api_path] in constants.OPENAPI_PATHS:
            return True

        if [method, api_path] in constants.PUBLIC_API_PATHS:
            return True
        
        return False
