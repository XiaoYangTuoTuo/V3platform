from typing import Generator, List, Optional
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class AIService:
    """
    AI服务层 - 集成智谱AI API
    """

    def __init__(self):
        self.system_prompt = (
            "你是一位专业的文献学教授，擅长解答关于"
            "校勘学、版本学、目录学的问题。请用通俗易懂的语言回答，"
            "并适当引用经典文献。你的回答应该："
            "1. 详细完整，全面回答用户的问题，不要刻意限制长度"
            "2. 适当引用古籍和学者观点"
            "3. 对于专业术语给出解释"
            "4. 如果问题超出文献学范围，诚实地说明你只专注于文献学领域"
        )

    def generate_response(
        self,
        message: str,
        history: List[dict],
        _user_id: Optional[str] = None,
    ) -> Generator[str, None, None]:
        """
        生成流式AI响应

        Args:
            message: 用户消息
            history: 对话历史
            _user_id: 用户ID（可选，当前未使用）

        Yields:
            文本片段
        """
        try:
            messages = self._build_context(message, history)

            if settings.ZHIPUAI_API_KEY:
                yield from self._call_zhipu_api(messages)
            else:
                yield from self._generate_mock_response(message)
        except Exception:
            yield "抱歉，发生了错误，请稍后重试"

    def _build_context(
        self, message: str, history: List[dict]
    ) -> List[dict]:
        """
        构建对话上下文
        """
        messages = [{"role": "system", "content": self.system_prompt}]

        # 添加历史记录（最多10条）
        for msg in history[-10:]:
            messages.append({
                "role": msg.get("role", "user"),
                "content": msg.get("content", "")
            })

        # 仅在历史记录为空或最后一条消息不是当前用户消息时添加
        if not history or history[-1].get("role") != "user" or history[-1].get("content") != message:
            messages.append({"role": "user", "content": message})
            
        return messages

    def _call_zhipu_api(
        self, messages: List[dict]
    ) -> Generator[str, None, None]:
        """
        调用智谱AI API（流式）
        """
        try:
            from zhipuai import ZhipuAI

            logger.info("调用智谱AI API，使用模型: glm-4.6")
            logger.info("API密钥存在: %s", bool(settings.ZHIPUAI_API_KEY))

            client = ZhipuAI(api_key=settings.ZHIPUAI_API_KEY)

            # 调整参数以获得更长的响应
            response = client.chat.completions.create(
                model="glm-4.6",
                messages=messages,
                stream=True,
                max_tokens=8000,  # 进一步提高最大标记数
                temperature=0.7,
                top_p=0.9,
            )

            logger.info("成功获取API响应流")

            chunk_count = 0
            total_content_length = 0
            for chunk in response:
                chunk_count += 1
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    total_content_length += len(content)
                    logger.info(f"API chunk {chunk_count}: {len(content)} chars, total: {total_content_length} chars")
                    logger.debug(f"Chunk content: {content[:50]}...")
                    yield content
                # 检查是否有finish_reason
                if chunk.choices[0].finish_reason:
                    logger.info(f"API response finished with reason: {chunk.choices[0].finish_reason}, total chunks: {chunk_count}, total length: {total_content_length}")
        except ImportError as e:
            logger.error("导入zhipuai模块失败: %s", e)
            yield from self._generate_mock_response(messages[-1]["content"])
        except Exception as e:
            logger.error("调用智谱AI API失败: %s: %s", type(e).__name__, e)
            yield from self._generate_mock_response(messages[-1]["content"])

    def _generate_mock_response(
        self, message: str
    ) -> Generator[str, None, None]:
        """
        生成模拟响应（当没有API密钥时使用）
        """
        mock_responses = {
            "校勘": (
                "关于校勘，建议你先对比底本和对校本的异同。"
                "如果发现字形相似但意义不同的字，可以查阅《康熙字典》"
                "或《说文解字》。校勘学是一门研究古籍版本异同、"
                "订正文字错误的学问，是文献学的重要分支。"
            ),
            "版本": (
                "版本鉴别主要看牌记、字体、避讳字等特征。"
                "不同朝代的刻书风格有显著差异："
                "宋版字迹端庄严谨，元版粗犷豪放，明版多变活泼，清版工整规范。"
            ),
            "目录": (
                "目录学是研究图书分类、编目和目录编制方法的学科。"
                "传统目录学以\"辨章学术，考镜源流\"为核心。"
                "四大目录学家刘向、刘歆、荀勖、李充的贡献尤为突出。"
            ),
            "装帧": (
                "古籍装帧形式主要有：卷轴装、经折装、蝴蝶装、线装书等。"
                "其中线装书是明清时期最流行的装帧形式，"
                "也是现代古籍修复的主要对象。"
            ),
            "竖排": (
                "阅读古籍竖排本时，建议从右向左、从上到下阅读。"
                "古籍中的避讳字需要特别注意（缺笔、改字），"
                "异体字要学会辨识。"
            ),
        }

        response_text = (
            "这是一个很好的问题！作为文献学AI学伴，"
            "我建议你先回顾一下相关章节的导读内容。"
            "或者你可以尝试在校勘实践中找找灵感。"
            "如果需要更详细的解答，可以具体描述你的疑问。"
        )

        message_lower = message.lower()
        for key, response in mock_responses.items():
            if key in message_lower:
                response_text = response
                break

        for char in response_text:
            yield char

    def get_suggestions(self) -> List[dict]:
        """
        获取快捷问题建议
        """
        return [
            {
                "id": "1",
                "question": "什么是校勘学？",
                "category": "基础概念",
                "icon": "book"
            },
            {
                "id": "2",
                "question": "如何鉴别版本？",
                "category": "版本学",
                "icon": "search"
            },
            {
                "id": "3",
                "question": "目录学的作用",
                "category": "目录学",
                "icon": "list"
            },
            {
                "id": "4",
                "question": "古籍装帧形式有哪些？",
                "category": "版本学",
                "icon": "file-text"
            },
            {
                "id": "5",
                "question": "怎样阅读古籍竖排本？",
                "category": "阅读方法",
                "icon": "library"
            },
            {
                "id": "6",
                "question": "帮我解释这个校勘记",
                "category": "实践问题",
                "icon": "help-circle"
            },
        ]

    def get_audio_list(self) -> List[dict]:
        """
        获取音频资源列表
        """
        return [
            {
                "id": "1",
                "title": "《论语·学而第一》",
                "author": "孔子",
                "duration": "5:30",
                "url": "/static/audio/lunyu.mp3",
                "category": "儒家经典"
            },
            {
                "id": "2",
                "title": "《孟子·梁惠王上》",
                "author": "孟子",
                "duration": "4:45",
                "url": "/static/audio/mengzi.mp3",
                "category": "儒家经典"
            },
            {
                "id": "3",
                "title": "《诗经·关雎》",
                "author": "佚名",
                "duration": "3:20",
                "url": "/static/audio/shijing.mp3",
                "category": "诗歌总集"
            },
            {
                "id": "4",
                "title": "《庄子·逍遥游》",
                "author": "庄子",
                "duration": "6:15",
                "url": "/static/audio/zhuangzi.mp3",
                "category": "道家经典"
            },
        ]


ai_service = AIService()
