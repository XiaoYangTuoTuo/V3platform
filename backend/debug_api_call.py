from app.core.config import settings
from app.services.ai_service import AIService
import logging

# 配置日志
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def test_api_call():
    logger.info("开始测试API调用...")
    logger.info(f"API密钥: {settings.ZHIPUAI_API_KEY}")
    
    ai_service = AIService()
    messages = ai_service._build_context("什么是校勘学？", [])
    
    logger.info(f"构建的消息: {messages}")
    
    try:
        logger.info("尝试调用_zhipu_api方法...")
        response = list(ai_service._call_zhipu_api(messages))
        logger.info(f"API响应成功: {''.join(response)}")
        return True
    except Exception as e:
        logger.error(f"API调用失败: {e}", exc_info=True)
        return False

if __name__ == "__main__":
    test_api_call()
