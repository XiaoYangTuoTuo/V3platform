from app.core.security import get_password_hash, verify_password

try:
    print("Testing hash...")
    h = get_password_hash("test")
    print(f"Hash: {h}")
    print("Testing long hash...")
    long_pwd = "a" * 80
    h2 = get_password_hash(long_pwd)
    print(f"Long Hash: {h2}")
except Exception as e:
    print(f"Error: {e}")
