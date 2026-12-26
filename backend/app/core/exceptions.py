from __future__ import annotations

from fastapi import HTTPException, status


class AppError(HTTPException):
    def __init__(self, status_code: int, detail: str, code: str = "APP_ERROR") -> None:
        super().__init__(status_code=status_code, detail={"detail": detail, "code": code})


class BadRequestError(AppError):
    def __init__(self, detail: str, code: str = "BAD_REQUEST") -> None:
        super().__init__(status.HTTP_400_BAD_REQUEST, detail, code)


class UnauthorizedError(AppError):
    def __init__(self, detail: str = "Authentication required", code: str = "UNAUTHORIZED") -> None:
        super().__init__(status.HTTP_401_UNAUTHORIZED, detail, code)


class ForbiddenError(AppError):
    def __init__(self, detail: str = "Insufficient permissions", code: str = "FORBIDDEN") -> None:
        super().__init__(status.HTTP_403_FORBIDDEN, detail, code)


class NotFoundError(AppError):
    def __init__(self, detail: str = "Resource not found", code: str = "NOT_FOUND") -> None:
        super().__init__(status.HTTP_404_NOT_FOUND, detail, code)


class ConflictError(AppError):
    def __init__(self, detail: str, code: str = "CONFLICT") -> None:
        super().__init__(status.HTTP_409_CONFLICT, detail, code)
