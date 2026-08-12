class AppException(Exception):
    """Base exception for application errors."""

    def __init__(
        self,
        message: str,
        status_code: int = 500
    ):
        self.message = message
        self.status_code = status_code

        super().__init__(message)


class InvalidInputException(AppException):
    """Raised when request input is invalid."""

    def __init__(self, message: str = "Invalid input"):
        super().__init__(
            message,
            status_code=400
        )


class EmptyDocumentException(AppException):
    """Raised when a document is empty."""

    def __init__(self, message: str = "Document cannot be empty"):
        super().__init__(
            message,
            status_code=400
        )


class DuplicateDocumentException(AppException):
    """Raised when a duplicate document is uploaded."""

    def __init__(
        self,
        message: str = "Document already exists"
    ):
        super().__init__(
            message,
            status_code=409
        )


class InvalidSearchQueryException(AppException):
    """Raised when search query is invalid."""

    def __init__(
        self,
        message: str = "Search query cannot be empty"
    ):
        super().__init__(
            message,
            status_code=400
        )


class AIServiceException(AppException):
    """Raised when AI service fails."""

    def __init__(
        self,
        message: str = "AI service failed"
    ):
        super().__init__(
            message,
            status_code=503
        )


class DatabaseException(AppException):
    """Raised when database operation fails."""

    def __init__(
        self,
        message: str = "Database operation failed"
    ):
        super().__init__(
            message,
            status_code=500
        )