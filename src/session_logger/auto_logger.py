"""
Auto Logger - 自动记录器

提供自动记录交互、任务状态管理和批量记录功能。
"""

import json
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Optional, List, Dict, Any

from .session_manager import SessionManager


class AutoLogger:
    """自动记录器
    
    提供便捷的自动记录接口，支持任务状态管理和批量记录。
    
    Attributes:
        manager: 会话管理器实例
        hook_state_file: 钩子状态文件路径
    """
    
    def __init__(self, base_dir: Optional[str] = None):
        """初始化自动记录器
        
        Args:
            base_dir: 数据存储的基础目录
        """
        self.manager = SessionManager(base_dir)
        self.hook_state_file = self.manager.base_dir / "hook_state.json"
        self._init_hook_state()
    
    def _init_hook_state(self) -> None:
        """初始化钩子状态"""
        if not self.hook_state_file.exists():
            state = {
                "current_task": None,
                "pending_interactions": [],
                "last_record_time": None,
                "auto_record_enabled": True
            }
            self._save_hook_state(state)
    
    def _load_hook_state(self) -> Dict[str, Any]:
        """加载钩子状态
        
        Returns:
            钩子状态字典
        """
        with open(self.hook_state_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _save_hook_state(self, state: Dict[str, Any]) -> None:
        """保存钩子状态
        
        Args:
            state: 钩子状态字典
        """
        with open(self.hook_state_file, 'w', encoding='utf-8') as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
    
    @staticmethod
    def _get_current_time() -> str:
        """获取当前时间（ISO 8601 格式）
        
        Returns:
            当前时间的字符串表示
        """
        tz = timezone(timedelta(hours=8))
        return datetime.now(tz).strftime("%Y-%m-%dT%H:%M:%S+08:00")
    
    @staticmethod
    def _extract_task_name(message: str) -> str:
        """从消息中提取任务名
        
        Args:
            message: 用户消息
            
        Returns:
            提取的任务名
        """
        keywords = ["帮我", "请", "创建", "开发", "修复", "整理", "检查", "更新"]
        
        for kw in keywords:
            if kw in message:
                return message.replace(kw, "").strip()[:50]
        
        return message[:50] if len(message) > 50 else message
    
    def start_task(self, task_name: str, first_message: Optional[str] = None) -> Dict[str, Any]:
        """开始新任务
        
        Args:
            task_name: 任务名称
            first_message: 第一条消息（可选）
            
        Returns:
            创建的会话数据
        """
        state = self._load_hook_state()
        
        if state["current_task"] and state["current_task"] != task_name:
            self._auto_save_pending()
        
        state["current_task"] = task_name
        state["last_record_time"] = self._get_current_time()
        self._save_hook_state(state)
        
        interaction = {
            "user_message": first_message or f"开始任务: {task_name}",
            "ai_actions": ["任务开始"],
            "files_changed": [],
            "summary": f"开始新任务: {task_name}"
        }
        
        return self.manager.create_session(task_name, interaction)
    
    def record_interaction(
        self,
        user_message: str,
        ai_actions: List[str],
        files_changed: Optional[List[str]] = None,
        summary: Optional[str] = None
    ) -> Dict[str, Any]:
        """记录交互
        
        Args:
            user_message: 用户消息
            ai_actions: AI 执行的操作列表
            files_changed: 修改的文件列表（可选）
            summary: 交互摘要（可选）
            
        Returns:
            更新后的会话数据
        """
        state = self._load_hook_state()
        
        if not state["current_task"]:
            task_name = self._extract_task_name(user_message)
            state["current_task"] = task_name
            self._save_hook_state(state)
        
        interaction = {
            "user_message": user_message,
            "ai_actions": ai_actions,
            "files_changed": files_changed or [],
            "summary": summary or user_message[:50]
        }
        
        result = self.manager.update_session(state["current_task"], interaction)
        
        state["last_record_time"] = self._get_current_time()
        self._save_hook_state(state)
        
        return result
    
    def queue_interaction(
        self,
        user_message: str,
        ai_actions: List[str],
        files_changed: Optional[List[str]] = None,
        summary: Optional[str] = None
    ) -> None:
        """将交互加入待记录队列
        
        Args:
            user_message: 用户消息
            ai_actions: AI 执行的操作列表
            files_changed: 修改的文件列表（可选）
            summary: 交互摘要（可选）
        """
        state = self._load_hook_state()
        
        pending = {
            "timestamp": self._get_current_time(),
            "user_message": user_message,
            "ai_actions": ai_actions,
            "files_changed": files_changed or [],
            "summary": summary or user_message[:50]
        }
        
        state["pending_interactions"].append(pending)
        self._save_hook_state(state)
    
    def flush_pending(self) -> None:
        """刷新待记录队列"""
        self._auto_save_pending()
    
    def _auto_save_pending(self) -> None:
        """自动保存待记录的交互"""
        state = self._load_hook_state()
        
        if not state["pending_interactions"]:
            return
        
        task_name = state["current_task"]
        if not task_name:
            return
        
        for interaction in state["pending_interactions"]:
            self.manager.update_session(
                task_name,
                {
                    "user_message": interaction["user_message"],
                    "ai_actions": interaction["ai_actions"],
                    "files_changed": interaction["files_changed"],
                    "summary": interaction["summary"]
                }
            )
        
        state["pending_interactions"] = []
        state["last_record_time"] = self._get_current_time()
        self._save_hook_state(state)
    
    def end_task(self, summary: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """结束当前任务
        
        Args:
            summary: 任务总结（可选）
            
        Returns:
            完成后的会话数据，如果没有当前任务则返回 None
        """
        state = self._load_hook_state()
        
        self._auto_save_pending()
        
        if state["current_task"]:
            result = self.manager.complete_session(state["current_task"])
            state["current_task"] = None
            self._save_hook_state(state)
            return result
        
        return None
    
    def pause_task(self) -> Optional[str]:
        """暂停当前任务
        
        Returns:
            暂停的任务名称，如果没有当前任务则返回 None
        """
        state = self._load_hook_state()
        self._auto_save_pending()
        
        if state["current_task"]:
            session = self.manager.get_session(state["current_task"])
            if session:
                session["status"] = "paused"
                session_file = self.manager.sessions_dir / f"{state['current_task']}.json"
                self.manager._save_json(session_file, session)
        
        return state["current_task"]
    
    def resume_task(self, task_name: Optional[str] = None) -> Optional[str]:
        """恢复任务
        
        Args:
            task_name: 任务名称（可选），如果为 None 则恢复当前任务
            
        Returns:
            恢复的任务名称
        """
        state = self._load_hook_state()
        
        if task_name:
            state["current_task"] = task_name
        elif state["current_task"]:
            pass
        else:
            return None
        
        session = self.manager.get_session(state["current_task"])
        if session and session["status"] == "paused":
            session["status"] = "in_progress"
            session_file = self.manager.sessions_dir / f"{state['current_task']}.json"
            self.manager._save_json(session_file, session)
        
        self._save_hook_state(state)
        return state["current_task"]
    
    def get_status(self) -> Dict[str, Any]:
        """获取当前状态
        
        Returns:
            状态字典，包含当前任务、待记录数量、自动记录开关等信息
        """
        state = self._load_hook_state()
        stats = self.manager.get_statistics()
        
        return {
            "current_task": state["current_task"],
            "pending_count": len(state["pending_interactions"]),
            "auto_record_enabled": state["auto_record_enabled"],
            "last_record_time": state["last_record_time"],
            "statistics": stats
        }
    
    def toggle_auto_record(self, enabled: Optional[bool] = None) -> bool:
        """切换自动记录开关
        
        Args:
            enabled: 是否启用自动记录（可选），如果为 None 则切换当前状态
            
        Returns:
            自动记录是否启用
        """
        state = self._load_hook_state()
        
        if enabled is None:
            state["auto_record_enabled"] = not state["auto_record_enabled"]
        else:
            state["auto_record_enabled"] = enabled
        
        self._save_hook_state(state)
        return state["auto_record_enabled"]
