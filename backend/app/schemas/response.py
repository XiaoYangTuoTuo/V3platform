from typing import Generic, TypeVar, Optional, Any
from pydantic import BaseModel, Field

T = TypeVar("T")

class ResponseMeta(BaseModel):
    page: Optional[int] = None
    per_page: Optional[int] = None
    total: Optional[int] = None

class ResponseModel(BaseModel, Generic[T]):
    success: bool = True
    message: str = "Operation successful"
    data: Optional[T] = None
    error: Optional[Any] = None
    meta: Optional[ResponseMeta] = None

class ErrorResponse(BaseModel):
    code: str
    message: str
    details: Optional[Any] = None
