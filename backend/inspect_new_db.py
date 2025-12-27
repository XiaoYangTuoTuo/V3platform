import sqlite3
import os

DB_PATH = r"C:\Alpaca\pro\新建文件夹\data\scholar_v3.db"

def inspect_new_db():
    if not os.path.exists(DB_PATH):
        print(f"Error: DB not found at {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    tables = ['users', 'documents']
    
    for table in tables:
        print(f"\n--- {table} ---")
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"Count: {count}")
            
            if count > 0:
                cursor.execute(f"SELECT * FROM {table} LIMIT 3")
                print(f"Sample: {cursor.fetchall()}")
        except Exception as e:
            print(f"Error reading {table}: {e}")

    conn.close()

if __name__ == "__main__":
    inspect_new_db()
