import requests
import json
import time

# 1. 登录获取access_token
login_url = "http://localhost:8000/api/v1/auth/login"
login_data = {"username": "admin", "password": "admin123"}

print("正在登录...")
login_response = requests.post(login_url, json=login_data)
login_response.raise_for_status()

response_data = login_response.json()
access_token = response_data.get("data", {}).get("access_token")
if not access_token:
    print("登录失败，无法获取access_token")
    print(f"响应内容: {response_data}")
    exit(1)

print(f"登录成功，access_token: {access_token}")

# 2. 调用AI聊天流式API
chat_url = "http://localhost:8000/api/v1/chat/stream"
headers = {
    "Authorization": f"Bearer {access_token}",
    "Content-Type": "application/json"
}
params = {
    "message": "你好",
    "history": "[]"
}

print("\n正在调用AI聊天API...")
chat_response = requests.get(chat_url, headers=headers, params=params, stream=True)
chat_response.raise_for_status()

print("\nAI响应:")
for chunk in chat_response.iter_content(chunk_size=None):
    if chunk:
        # 解码并处理SSE事件
        chunk_str = chunk.decode('utf-8')
        # 分割多行
        lines = chunk_str.split('\n')
        for line in lines:
            if line.startswith('data:'):
                data_part = line[5:].strip()
                if data_part:
                    try:
                        data = json.loads(data_part)
                        if data.get('content'):
                            print(data['content'], end='', flush=True)
                        if data.get('done'):
                            print()
                            exit(0)
                    except json.JSONDecodeError as e:
                        print(f"\nJSON解析错误: {e}")
                    except Exception as e:
                        print(f"\n处理数据时出错: {e}")
