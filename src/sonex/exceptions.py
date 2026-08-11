class SonexError(Exception):
    """Base exception for all Sonex SDK errors."""


class SonexAPIError(SonexError):
    """Raised when the Sonex API returns an error response."""

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        error: str | None = None,
        response=None,
    ):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error = error
        self.response = response

    def __str__(self) -> str:
        if self.status_code:
            return f"{self.status_code}: {self.message}"
        return self.message


class AuthenticationError(SonexAPIError):
    """Raised when the API key is missing or invalid."""


class InsufficientBalanceError(SonexAPIError):
    """Raised when the account has insufficient balance."""


class RateLimitError(SonexAPIError):
    """Raised when the API rate limit is exceeded."""

    def __init__(
        self,
        message: str,
        status_code: int = 429,
        retry_after: int | None = None,
        error: str | None = None,
        response=None,
    ):
        super().__init__(
            message=message,
            status_code=status_code,
            error=error,
            response=response,
        )
        self.retry_after = retry_after


class NotFoundError(SonexAPIError):
    """Raised when a requested resource does not exist."""


class ValidationError(SonexAPIError):
    """Raised when the API rejects the request because of invalid input."""