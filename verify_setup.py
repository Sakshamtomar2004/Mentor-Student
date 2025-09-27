#!/usr/bin/env python3
"""Setup verification script for Student-Mentor Platform"""

import sys
import importlib

def check_module(module_name, display_name=None):
    if display_name is None:
        display_name = module_name

    try:
        module = importlib.import_module(module_name)
        version = getattr(module, '__version__', 'unknown')
        print(f"✅ {display_name}: {version}")
        return True
    except ImportError:
        print(f"❌ {display_name}: Not installed")
        return False

def main():
    print("🔍 Verifying Student-Mentor Platform Setup...")
    print(f"Python version: {sys.version}")
    print("-" * 50)

    modules_to_check = [
        ('fastapi', 'FastAPI'),
        ('uvicorn', 'Uvicorn'),
        ('pydantic', 'Pydantic'),
        ('sqlalchemy', 'SQLAlchemy'),
        ('tensorflow', 'TensorFlow'),
        ('sklearn', 'Scikit-learn'),
        ('langchain', 'LangChain'),
        ('numpy', 'NumPy'),
        ('sqlite3', 'SQLite3'),
    ]

    success_count = 0
    for module_name, display_name in modules_to_check:
        if check_module(module_name, display_name):
            success_count += 1

    print("-" * 50)
    print(f"✅ {success_count}/{len(modules_to_check)} modules installed correctly")

    if success_count == len(modules_to_check):
        print("🎉 Setup verification successful! You're ready to go!")
    else:
        print("⚠️  Some modules are missing. Please check the installation.")
        return 1

    return 0

if __name__ == "__main__":
    sys.exit(main())
