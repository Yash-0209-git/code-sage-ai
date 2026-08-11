from fastapi import HTTPException, status


class DomainException(Exception):
    """Base exception for domain layer errors."""
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class NotFoundException(DomainException):
    """Exception raised when an entity is not found."""
    pass


class AlreadyExistsException(DomainException):
    """Exception raised when an entity already exists."""
    pass


class UnauthorizedException(DomainException):
    """Exception raised for unauthorized access."""
    pass


class InvalidCredentialsException(DomainException):
    """Exception raised for invalid login credentials."""
    pass


def create_http_exception(exception: DomainException) -> HTTPException:
    if isinstance(exception, NotFoundException):
        return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=exception.message)
    elif isinstance(exception, AlreadyExistsException):
        return HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exception.message)
    elif isinstance(exception, InvalidCredentialsException):
        return HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=exception.message,
            headers={"WWW-Authenticate": "Bearer"},
        )
    elif isinstance(exception, UnauthorizedException):
        return HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=exception.message)
    else:
        return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=exception.message)
