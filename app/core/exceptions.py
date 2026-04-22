from typing import Type

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class DomainException(Exception):
    """Exceção base do domínio."""
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class NotFoundException(DomainException):
    """Exceção para recurso não encontrado."""
    pass


class BusinessRuleException(DomainException):
    """Exceção para violação de regra de negócio."""
    pass


def setup_exception_handlers(app: FastAPI):
    """Registra os handlers de exceção globais."""

    @app.exception_handler(NotFoundException)
    async def not_found_handler(request: Request, exc: NotFoundException):
        return JSONResponse(
            status_code=404,
            content={"message": exc.message},
        )

    @app.exception_handler(BusinessRuleException)
    async def business_rule_handler(request: Request, exc: BusinessRuleException):
        return JSONResponse(
            status_code=400,
            content={"message": exc.message},
        )

    @app.exception_handler(DomainException)
    async def domain_handler(request: Request, exc: DomainException):
        return JSONResponse(
            status_code=400,
            content={"message": exc.message},
        )
