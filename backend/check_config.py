from app.core.config import settings

print(f"ZHIPUAI_API_KEY 是否设置: {bool(settings.ZHIPUAI_API_KEY)}")
print(f"ZHIPUAI_API_KEY 内容: {settings.ZHIPUAI_API_KEY}")
print(f"API密钥格式是否正确 ({'id.secret'}): {'true' if settings.ZHIPUAI_API_KEY and '.' in settings.ZHIPUAI_API_KEY else 'false'}")
