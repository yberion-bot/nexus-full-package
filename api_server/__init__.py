"""
API Server package initialization.
"""

__version__ = "1.0.0-beta"
__author__ = "Yberion AI"
__description__ = "Yberion OS REST API Server"

from .main import app

__all__ = ["app"]
