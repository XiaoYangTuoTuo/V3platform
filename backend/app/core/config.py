from pydantic_settings import BaseSettings
from typing import Optional, ClassVar
import os


class Settings(BaseSettings):
    """应用配置"""
    
    # 项目信息
    PROJECT_NAME: str = "文献学教学智慧平台 v3.0"
    VERSION: str = "3.0.0"
    API_V1_PREFIX: str = "/api/v1"
    
    # 数据库配置
    # Use absolute path to avoid CWD ambiguity
    BASE_DIR: ClassVar[str] = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    DATA_DIR: ClassVar[str] = os.path.join(os.path.dirname(BASE_DIR), "data")
    SQLITE_DB_PATH: str = os.path.join(DATA_DIR, "scholar_v3.db")
    SQLALCHEMY_DATABASE_URI: str = f"sqlite+aiosqlite:///{SQLITE_DB_PATH}"
    
    # JWT 认证配置
    SECRET_KEY: str = "your-secret-key-here-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24小时
    
    # CORS 配置
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]
    
    # 智谱AI配置
    ZHIPUAI_API_KEY: Optional[str] = None
    
    class Config:
        case_sensitive = True
        env_file = ".env"


settings = Settings()
