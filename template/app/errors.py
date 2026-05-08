from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException


class AppError(Exception):
    def __init__(
        self,
        *,
        status_code: int = 500,
        code: str = "system.internal_error",
        detail: str = "Internal error",
    ) -> None:
        self.status_code = status_code
        self.code = code
        self.detail = detail


class NotFound(AppError):
    def __init__(
        self, detail: str = "Not found", code: str = "request.not_found"
    ) -> None:
        super().__init__(status_code=404, code=code, detail=detail)


class BadRequest(AppError):
    def __init__(
        self, detail: str = "Bad request", code: str = "request.bad_request"
    ) -> None:
        super().__init__(status_code=400, code=code, detail=detail)


class Unauthorized(AppError):
    def __init__(
        self,
        detail: str = "Unauthorized",
        code: str = "auth.invalid_credentials",
    ) -> None:
        super().__init__(status_code=401, code=code, detail=detail)


class Forbidden(AppError):
    def __init__(
        self,
        detail: str = "Forbidden",
        code: str = "auth.insufficient_permissions",
    ) -> None:
        super().__init__(status_code=403, code=code, detail=detail)


def error_response(
    request: Request, status_code: int, code: str, message: str
) -> JSONResponse:
    request_id = getattr(request.state, "request_id", None)
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "request_id": request_id,
            }
        },
    )


def add_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        return error_response(request, exc.status_code, exc.code, exc.detail)

    @app.exception_handler(HTTPException)
    async def handle_http_error(request: Request, exc: HTTPException) -> JSONResponse:
        code = "system.internal_error"
        if exc.status_code == 401:
            code = "auth.invalid_credentials"
        elif exc.status_code == 403:
            code = "auth.insufficient_permissions"
        elif exc.status_code == 404:
            code = "request.not_found"
        return error_response(request, exc.status_code, code, str(exc.detail))

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        return error_response(
            request,
            422,
            "request.validation_failed",
            "Request validation failed.",
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        return error_response(
            request,
            500,
            "system.internal_error",
            "Internal error.",
        )
