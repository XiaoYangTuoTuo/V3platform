import sqlite3
import os

DB_PATH = r"C:\Alpaca\pro\新建文件夹\data\scholar.db"

def inspect_db():
    if not os.path.exists(DB_PATH):
        print(f"Error: DB not found at {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    tables = ['documents']
    
    for table in tables:
        print(f"\n--- {table} ---")
        try:
            cursor.execute(f"PRAGMA table_info({table})")
            columns = cursor.fetchall()
            for col in columns:
                # cid, name, type, notnull, dflt_value, pk
                print(f"{col[1]} ({col[2]})")
            
            # Sample data
            cursor.execute(f"SELECT * FROM {table} LIMIT 1")
            print(f"Sample: {cursor.fetchone()}")
        except Exception as e:
            print(f"Error reading {table}: {e}")

    conn.close()

if __name__ == "__main__":
    inspect_db()
