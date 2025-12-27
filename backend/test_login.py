import requests
import json

# 登录测试
login_url = "http://localhost:8000/api/v1/auth/login"
login_data = {"username": "admin", "password": "admin123"}

print("正在测试登录...")
try:
    login_response = requests.post(login_url, json=login_data)
    print(f"状态码: {login_response.status_code}")
    print(f"响应头: {login_response.headers}")
    print(f"响应内容: {login_response.text}")
    
    if login_response.status_code == 200:
        try:
            data = login_response.json()
            print(f"JSON解析成功: {data}")
            access_token = data.get("access_token")
            if access_token:
                print(f"成功获取access_token: {access_token}")
            else:
                print("响应中没有找到access_token")
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}")
    else:
        print("登录失败")
except Exception as e:
    print(f"请求异常: {e}")
