from app.core.config import settings
from app.services.ai_service import ai_service

# 检查API密钥
print(f"API密钥是否存在: {bool(settings.ZHIPUAI_API_KEY)}")
print(f"API密钥: {settings.ZHIPUAI_API_KEY}")

# 测试AI服务
print("\n测试AI服务响应...")
try:
    # 测试真实API调用
    messages = ai_service._build_context("什么是校勘学？", [])
    print(f"构建的消息上下文: {messages}")
    
    # 测试API调用
    print("\n尝试调用真实API...")
    response = list(ai_service._call_zhipu_api(messages))
    print(f"API响应: {''.join(response)}")
except Exception as e:
    print(f"API调用错误: {e}")
    import traceback
    traceback.print_exc()
