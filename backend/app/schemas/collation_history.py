"""校勘记录历史 Schemas"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CollationRecordHistoryResponse(BaseModel):
    """校勘记录历史响应"""
    id: str
    collation_record_id: str
    content: str
    version_number: int
    created_at: datetime
    created_by: Optional[str] = None
    
    class Config:
        from_attributes = True

