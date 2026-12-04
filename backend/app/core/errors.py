from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from starlette.exceptions import HTTPException as StarletteHTTPException


def instalar_manejadores_errores(app: FastAPI) -> None:
    @app.exception_handler(StarletteHTTPException)
    async def manejar_http_error(_: Request, exc: StarletteHTTPException) -> JSONResponse:
        codes = {
            400: "BUSINESS_RULE_ERROR",
            401: "UNAUTHENTICATED",
            403: "FORBIDDEN",
            404: "NOT_FOUND",
            409: "CONFLICT",
            422: "VALIDATION_ERROR",
        }
        message = exc.detail if isinstance(exc.detail, str) else "La solicitud no pudo procesarse."
        code = codes.get(exc.status_code, "HTTP_ERROR")
        if exc.status_code == 409 and message in {"TOKEN_NO_REVOCADO", "SOLICITUD_NO_PENDIENTE"}:
            code = message
            message = "El estado actual del token o de la solicitud no permite esta operación."
        return JSONResponse(
            status_code=exc.status_code,
            headers=exc.headers,
            content={"error": {"code": code, "message": message, "details": []}},
        )

    @app.exception_handler(RequestValidationError)
    async def manejar_validacion(_: Request, exc: RequestValidationError) -> JSONResponse:
        details = [
            {
                "location": list(error.get("loc", ())),
                "message": error.get("msg", "Valor inválido."),
                "code": error.get("type", "value_error"),
            }
            for error in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "La solicitud contiene datos inválidos.",
                    "details": details,
                }
            },
        )

    @app.exception_handler(IntegrityError)
    async def manejar_integridad(_: Request, __: IntegrityError) -> JSONResponse:
        return JSONResponse(
            status_code=409,
            content={
                "error": {
                    "code": "CONFLICT",
                    "message": "La operación entra en conflicto con un registro existente.",
                    "details": [],
                }
            },
        )

    @app.exception_handler(Exception)
    async def manejar_error_interno(_: Request, __: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "Ocurrió un error interno.",
                    "details": [],
                }
            },
        )
