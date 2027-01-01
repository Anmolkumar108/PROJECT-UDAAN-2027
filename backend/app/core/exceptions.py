"""Custom domain exceptions for clean API error responses."""


class UdaanException(Exception):
    """Base application exception."""

    def __init__(self, message: str, status_code: int = 400, code: str = "BAD_REQUEST"):
        self.message = message
        self.status_code = status_code
        self.code = code
        super().__init__(message)


class NotFoundException(UdaanException):
    def __init__(self, message: str = "Resource not found"):
        super().__init__(message=message, status_code=404, code="NOT_FOUND")


class ConflictException(UdaanException):
    def __init__(self, message: str = "Resource already exists"):
        super().__init__(message=message, status_code=409, code="CONFLICT")


class ValidationException(UdaanException):
    def __init__(self, message: str = "Invalid input"):
        super().__init__(message=message, status_code=422, code="VALIDATION_ERROR")
