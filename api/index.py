"""
Vercel Python serverless entry for FastAPI.
All /api/* traffic is routed here (see vercel.json).
"""
import sys
from pathlib import Path

# backend/ is on sys.path so `from app...` and `from main import app` work
BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from main import app  # noqa: E402  — FastAPI ASGI app exported for Vercel
