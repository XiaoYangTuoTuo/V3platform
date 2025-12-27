from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from app.schemas.response import ResponseModel, ErrorResponse
from typing import Any, Dict
import logging
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

logger = logging.getLogger(__name__)

class AppException(Exception):
    def __init__(self, code: str, message: str, status_code: int = 400, details: Any = None):
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details

async def global_exception_handler(request: Request, exc: Exception):
    """全局异常处理器 - 增强日志和错误分类"""
    # 自定义应用异常
    if isinstance(exc, AppException):
        logger.warning(f"App exception: {exc.message}", extra={
            "code": exc.code,
            "path": request.url.path,
            "details": exc.details
        })
        return JSONResponse(
            status_code=exc.status_code,
            content=ResponseModel(
                success=False,
                message=exc.message,
                error=ErrorResponse(
                    code=exc.code,
                    message=exc.message,
                    details=exc.details
                )
            ).model_dump()
        )
    
    # HTTP异常
    if isinstance(exc, HTTPException):
        logger.info(f"HTTP exception: {exc.detail}", extra={
            "status_code": exc.status_code,
            "path": request.url.path
        })
        return JSONResponse(
            status_code=exc.status_code,
            content=ResponseModel(
                success=False,
                message=exc.detail,
                error=ErrorResponse(
                    code="HTTP_ERROR",
                    message=exc.detail
                )
            ).model_dump()
        )
    
    # 数据库完整性错误
    if isinstance(exc, IntegrityError):
        logger.error(f"Database integrity error: {str(exc)}", exc_info=True)
        return JSONResponse(
            status_code=400,
            content=ResponseModel(
                success=False,
                message="数据完整性错误,请检查输入数据",
                error=ErrorResponse(
                    code="INTEGRITY_ERROR",
                    message="数据库约束违反"
                )
            ).model_dump()
        )
    
    # SQLAlchemy错误
    if isinstance(exc, SQLAlchemyError):
        logger.error(f"Database error: {str(exc)}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content=ResponseModel(
                success=False,
                message="数据库操作失败",
                error=ErrorResponse(
                    code="DATABASE_ERROR",
                    message="数据库错误"
                )
            ).model_dump()
        )
    
    # 未处理的异常
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True, extra={
        "path": request.url.path,
        "method": request.method
    })
    return JSONResponse(
        status_code=500,
        content=ResponseModel(
            success=False,
            message="服务器内部错误",
            error=ErrorResponse(
                code="INTERNAL_ERROR",
                message="服务器处理请求时发生错误"
            )
        ).model_dump()
    )

