"""
Root-level package proxy for SkillBridge AI.
Enables running `python -c "from app..."` or importing `app` directly
from the repository root without setting PYTHONPATH manually.
"""
import os
import sys

_root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
_backend_dir = os.path.join(_root_dir, "backend")
_backend_app_dir = os.path.join(_backend_dir, "app")

if os.path.isdir(_backend_dir) and _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

if os.path.isdir(_backend_app_dir) and _backend_app_dir not in __path__:
    __path__.insert(0, _backend_app_dir)
