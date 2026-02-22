"""
测试：会话管理器
"""

import pytest
import tempfile
import shutil
from pathlib import Path

from session_logger import SessionManager


@pytest.fixture
def temp_dir():
    """临时目录 fixture"""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    shutil.rmtree(temp_path)


def test_init(temp_dir):
    """测试初始化"""
    manager = SessionManager(temp_dir)
    
    assert manager.base_dir == temp_dir
    assert manager.sessions_dir.exists()
    assert manager.index_file.exists()


def test_create_session(temp_dir):
    """测试创建会话"""
    manager = SessionManager(temp_dir)
    
    session = manager.create_session(
        "测试任务",
        {
            "user_message": "测试消息",
            "ai_actions": ["测试操作"],
            "files_changed": ["test.py"],
            "summary": "测试摘要"
        }
    )
    
    assert session['task_name'] == "测试任务"
    assert session['status'] == "in_progress"
    assert len(session['interactions']) == 1
    assert session['metadata']['total_interactions'] == 1


def test_update_session(temp_dir):
    """测试更新会话"""
    manager = SessionManager(temp_dir)
    
    manager.create_session("测试任务", {
        "user_message": "第一条消息",
        "ai_actions": [],
        "files_changed": [],
        "summary": "摘要"
    })
    
    session = manager.update_session("测试任务", {
        "user_message": "第二条消息",
        "ai_actions": ["操作"],
        "files_changed": ["file.py"],
        "summary": "更新"
    })
    
    assert session['metadata']['total_interactions'] == 2
    assert len(session['interactions']) == 2


def test_complete_session(temp_dir):
    """测试完成会话"""
    manager = SessionManager(temp_dir)
    
    manager.create_session("测试任务", {
        "user_message": "测试",
        "ai_actions": [],
        "files_changed": [],
        "summary": "测试"
    })
    
    session = manager.complete_session("测试任务")
    
    assert session['status'] == "completed"
    assert session['completed_at'] is not None


def test_get_session(temp_dir):
    """测试获取会话"""
    manager = SessionManager(temp_dir)
    
    manager.create_session("测试任务", {
        "user_message": "测试",
        "ai_actions": [],
        "files_changed": [],
        "summary": "测试"
    })
    
    session = manager.get_session("测试任务")
    
    assert session is not None
    assert session['task_name'] == "测试任务"
    
    session = manager.get_session("不存在的任务")
    assert session is None


def test_list_sessions(temp_dir):
    """测试列出会话"""
    manager = SessionManager(temp_dir)
    
    manager.create_session("任务1", {
        "user_message": "测试",
        "ai_actions": [],
        "files_changed": [],
        "summary": "测试"
    })
    
    manager.create_session("任务2", {
        "user_message": "测试",
        "ai_actions": [],
        "files_changed": [],
        "summary": "测试"
    })
    
    sessions = manager.list_sessions()
    assert len(sessions) == 2
    
    manager.complete_session("任务1")
    completed = manager.list_sessions(status="completed")
    assert len(completed) == 1


def test_get_statistics(temp_dir):
    """测试获取统计信息"""
    manager = SessionManager(temp_dir)
    
    manager.create_session("任务1", {
        "user_message": "测试",
        "ai_actions": [],
        "files_changed": [],
        "summary": "测试"
    })
    
    manager.create_session("任务2", {
        "user_message": "测试",
        "ai_actions": [],
        "files_changed": [],
        "summary": "测试"
    })
    
    stats = manager.get_statistics()
    
    assert stats['total_tasks'] == 2
    assert stats['active_tasks'] == 2
    assert stats['completed_tasks'] == 0


def test_delete_session(temp_dir):
    """测试删除会话"""
    manager = SessionManager(temp_dir)
    
    manager.create_session("测试任务", {
        "user_message": "测试",
        "ai_actions": [],
        "files_changed": [],
        "summary": "测试"
    })
    
    success = manager.delete_session("测试任务")
    assert success is True
    
    session = manager.get_session("测试任务")
    assert session is None
    
    success = manager.delete_session("不存在的任务")
    assert success is False


def test_sanitize_task_name():
    """测试任务名清理"""
    manager = SessionManager()
    
    assert manager._sanitize_task_name("正常任务") == "正常任务"
    assert manager._sanitize_task_name("任务/测试") == "任务_测试"
    assert manager._sanitize_task_name("a" * 150) == "a" * 100
