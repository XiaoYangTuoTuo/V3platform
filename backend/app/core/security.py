from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import settings

# 密码加密上下文
# 仅使用sha256_crypt，避免passlib和bcrypt 5.0.0的兼容性问题
pwd_context = CryptContext(
    schemes=["sha256_crypt"],
    default="sha256_crypt",
    deprecated="auto",
    # sha256_crypt 配置 - 使用推荐的最小轮数
    sha256_crypt__default_rounds=5000
)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码，确保密码长度不超过72字节"""
    # 截断密码，确保不超过72字节
    safe_password = plain_password[:72]
    return pwd_context.verify(safe_password, hashed_password)


def get_password_hash(password: str) -> str:
    """生成密码哈希，确保密码长度不超过72字节"""
    # 截断密码，确保不超过72字节
    safe_password = password[:72]
    return pwd_context.hash(safe_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """生成 JWT Token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> Optional[str]:
    """解码 JWT Token"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        return user_id
    except JWTError:
        return None
