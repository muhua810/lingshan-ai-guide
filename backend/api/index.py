"""
Vercel Serverless Function Entry Point
将 FastAPI 应用适配为 Vercel Serverless Function
"""

import sys
import os

# 添加 backend 目录到 Python 路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.main_simple import app

# Vercel 会自动处理这个
handler = app
