import sys
import os
import asyncio

# Ensure app is in path
sys.path.append(os.getcwd())

from app.db.base import Base
# Import all models to ensure they are registered
from app.models import User, Student, Course, Assignment

def check_models():
    print("Checking SQLAlchemy Models...")
    expected_tables = {'users', 'students', 'courses', 'assignments', 'collation_records', 'user_points', 'documents', 'texts'}
    # Note: documents/texts/collation/points might be from legacy or partially imported. 
    # Let's check what's actually there.
    
    registered_tables = set(Base.metadata.tables.keys())
    print(f"Registered Tables: {registered_tables}")
    
    missing = expected_tables - registered_tables
    # We haven't touched documents/texts/collation yet in this phase really, but they were in __init__.py
    # Let's see if they load.
    
    if 'users' in registered_tables and 'students' in registered_tables and 'courses' in registered_tables and 'assignments' in registered_tables:
        print("SUCCESS: Core V3 tables are registered.")
    else:
        print(f"ERROR: Missing core tables. Missing: {expected_tables - registered_tables}")
        sys.exit(1)

def check_app_startup():
    print("\nChecking FastAPI App Startup...")
    try:
        from app.main import app
        print("SUCCESS: FastAPI app imported successfully.")
    except Exception as e:
        print(f"ERROR: Failed to import app. {e}")
        sys.exit(1)

if __name__ == "__main__":
    check_models()
    check_app_startup()
