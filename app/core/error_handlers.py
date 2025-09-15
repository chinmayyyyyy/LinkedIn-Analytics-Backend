from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
import logging
from typing import Union

from app.core.exceptions import CustomHTTPException

logger = logging.getLogger(__name__)

async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Handle standard HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "type": "HTTP_ERROR",
                "message": exc.detail,
                "status_code": exc.status_code
            }
        }
    )

async def custom_http_exception_handler(request: Request, exc: CustomHTTPException) -> JSONResponse:
    """Handle custom HTTP exceptions with additional context"""
    content = {
        "error": {
            "type": exc.error_code or "CUSTOM_ERROR",
            "message": exc.detail,
            "status_code": exc.status_code
        }
    }
    
    if exc.context:
        content["error"]["context"] = exc.context
    
    return JSONResponse(
        status_code=exc.status_code,
        content=content,
        headers=exc.headers
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Handle request validation errors"""
    logger.warning(f"Validation error: {exc.errors()}")
    
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "type": "VALIDATION_ERROR",
                "message": "Request validation failed",
                "details": exc.errors()
            }
        }
    )

async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    """Handle SQLAlchemy database errors"""
    logger.error(f"Database error: {str(exc)}")
    
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "type": "DATABASE_ERROR",
                "message": "A database error occurred",
                "details": "Please try again later"
            }
        }
    )

async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle unexpected exceptions"""
    logger.error(f"Unexpected error: {str(exc)}", exc_info=True)
    
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "type": "INTERNAL_ERROR",
                "message": "An unexpected error occurred",
                "details": "Please contact support if this persists"
            }
        }
    )