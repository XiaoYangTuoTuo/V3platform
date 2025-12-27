from app.core.config import settings
import os
print("当前工作目录:", os.getcwd())
print("是否存在.env文件:", os.path.exists(".env"))
print("API密钥:", settings.ZHIPUAI_API_KEY)
print("配置来源:", settings.Config.env_file)
