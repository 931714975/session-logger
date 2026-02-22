"""
Session Logger - 会话记录器

一个灵活的会话记录和管理工具，支持增量更新、自动记录和跨会话查询。
"""

__version__ = "1.0.0"
__author__ = "Session Logger Contributors"

from .session_manager import SessionManager
from .auto_logger import AutoLogger
from .session_indexer import SessionIndexer

__all__ = [
    "SessionManager",
    "AutoLogger",
    "SessionIndexer"
]
