import traceback

from fastapi import status
from pydantic import ValidationError

from core.constants import error_messages
from core.logging import logger


class ResourceNotFound(Exception):
    def __init__(self):
        self.message = error_messages.RESOURCE_NOT_FOUND
        self.status_code = status.HTTP_404_NOT_FOUND

class InvalidUserException(Exception):
    def __init__(self, message):
        self.message = message
        self.status_code = self.get_status_code()
        super().__init__(message)


    def get_status_code(self):
        if self.message == error_messages.INVALID_USER_EXCEPTION['INVALID_USER_NAME_PASSWORD']:
            return status.HTTP_401_UNAUTHORIZED
        
        elif self.message == error_messages.INVALID_USER_EXCEPTION['EMAIL_NOT_FOUND']:
            return status.HTTP_400_BAD_REQUEST

        elif self.message == error_messages.INVALID_USER_EXCEPTION['USER_NOT_CONFIRMED']:
            return status.HTTP_401_UNAUTHORIZED

        elif self.message == error_messages.INTERNAL_SERVER_ERROR['PASSWORD_RESET_REQUIRED']:
            return status.HTTP_401_UNAUTHORIZED

        else:
            return status.HTTP_403_FORBIDDEN


class DatabaseException(Exception):
    def __init__(self, message, status_code):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class CustomException(Exception):
    def __init__(self, error):
        self.error = error 
        self.status_code = self.get_status_code()
        self.message = self.get_message()
        logger.error(self.message)
        self.print_exception()
        super().__init__(error)

    def get_status_code(self):
        if self.error is type(ResourceNotFound):
            return status.HTTP_404_NOT_FOUND
        else:
            return status.HTTP_500_INTERNAL_SERVER_ERROR
        

    def get_message(self):
        if self.error is type(ResourceNotFound):
            return "Resource not Found"
        else:
            return "Internal Server Error"

 
    def print_exception(self):
        logger.error(traceback.format_exc())
        logger.error(self.message)
        return self.message


class CustomValidationError(Exception):
    def __init__(self, errors, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY):
        self.status_code = status_code
        self.message = self.format_errors(errors)

    def format_errors(self, errors):
        if isinstance(errors, ValidationError):
            return [
                {"field": err["loc"][-1], "message": err["msg"]}
                for err in errors.errors()
            ]
        return errors

class InvalidFileFormat(Exception):
    def __init__(self, message):
        self.message = message
        self.status_code = status.HTTP_400_BAD_REQUEST
        super().__init__(message)
