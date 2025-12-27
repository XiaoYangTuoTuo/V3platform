import sys
import logging
from app.services.ai_service import ai_service

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_long_response():
    """测试AI长响应"""
    try:
        message = "请详细解释一下校勘学的历史发展，包括各个时期的主要代表人物和他们的贡献，以及校勘学的主要方法和现代应用，尽可能详细地回答"
        history = []
        
        logger.info("开始测试长响应")
        response_text = ""
        chunk_count = 0
        
        for chunk in ai_service.generate_response(message, history, "test_user"):
            chunk_count += 1
            response_text += chunk
            
            # 每10个chunk记录一次进度
            if chunk_count % 10 == 0:
                logger.info(f"已接收 {chunk_count} 个chunk，总长度: {len(response_text)} 字符")
                # 显示部分内容
                logger.debug(f"最新内容: {chunk[:50]}...")
        
        logger.info(f"测试完成，共接收 {chunk_count} 个chunk，总长度: {len(response_text)} 字符")
        logger.info(f"响应内容: {response_text[:200]}...")
        logger.info(f"响应末尾: {response_text[-200:]}...")
        
        return len(response_text)
    except Exception as e:
        logger.error(f"测试失败: {e}")
        return 0

if __name__ == "__main__":
    sys.path.append(".")
    total_length = test_long_response()
    logger.info(f"最终响应长度: {total_length} 字符")
