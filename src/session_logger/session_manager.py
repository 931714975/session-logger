"""
Session Manager - 会话管理器

提供会话的创建、更新、查询和统计功能。
"""

import json
import hashlib
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Optional, Dict, List, Any


class SessionManager:
    """会话管理器
    
    负责管理会话的生命周期，包括创建、更新、完成和查询会话。
    所有会话数据以 JSON 格式存储在本地文件系统中。
    
    Attributes:
        base_dir: 数据存储的基础目录
        sessions_dir: 会话文件存储目录
        index_file: 索引文件路径
    """
    
    def __init__(self, base_dir: Optional[str] = None):
        """初始化会话管理器
        
        Args:
            base_dir: 数据存储的基础目录。如果为 None，则使用默认目录
                      (当前目录下的 data 文件夹)
        """
        if base_dir is None:
            base_dir = Path.cwd() / "data"
        
        self.base_dir = Path(base_dir)
        self.sessions_dir = self.base_dir / "sessions"
        self.index_file = self.base_dir / "index.json"
        
        self.sessions_dir.mkdir(parents=True, exist_ok=True)
        
        if not self.index_file.exists():
            self._init_index()
    
    def _init_index(self) -> None:
        """初始化索引文件"""
        index_data = {
            "tasks": [],
            "statistics": {
                "total_tasks": 0,
                "active_tasks": 0,
                "completed_tasks": 0,
                "total_interactions": 0
            },
            "last_updated": self._get_current_time(),
            "version": "1.0.0"
        }
        self._save_json(self.index_file, index_data)
    
    @staticmethod
    def _get_current_time() -> str:
        """获取当前时间（ISO 8601 格式）
        
        Returns:
            当前时间的字符串表示
        """
        tz = timezone(timedelta(hours=8))
        return datetime.now(tz).strftime("%Y-%m-%dT%H:%M:%S+08:00")
    
    @staticmethod
    def _sanitize_task_name(task_name: str) -> str:
        """清理任务名，生成合法的文件名
        
        Args:
            task_name: 原始任务名
            
        Returns:
            清理后的文件名
        """
        sanitized = re.sub(r'[\/\\:*?"<>|]', '_', task_name)
        sanitized = sanitized.strip()
        
        if len(sanitized) > 100:
            sanitized = sanitized[:100]
        
        if not sanitized:
            sanitized = hashlib.md5(task_name.encode('utf-8')).hexdigest()[:12]
        
        return sanitized
    
    def _load_json(self, file_path: Path) -> Dict[str, Any]:
        """加载 JSON 文件
        
        Args:
            file_path: JSON 文件路径
            
        Returns:
            解析后的 JSON 数据
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _save_json(self, file_path: Path, data: Dict[str, Any]) -> None:
        """保存 JSON 文件
        
        Args:
            file_path: JSON 文件路径
            data: 要保存的数据
        """
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def _update_index(self, task_name: str, task_id: str, 
                     session_data: Dict[str, Any]) -> None:
        """更新索引文件
        
        Args:
            task_name: 任务名称
            task_id: 任务 ID
            session_data: 会话数据
        """
        index = self._load_json(self.index_file)
        
        task_index = None
        for i, task in enumerate(index['tasks']):
            if task['task_id'] == task_id:
                task_index = i
                break
        
        task_info = {
            "task_name": task_name,
            "task_id": task_id,
            "file_path": f"sessions/{task_id}.json",
            "status": session_data['status'],
            "created_at": session_data['created_at'],
            "updated_at": session_data['updated_at'],
            "interaction_count": session_data['metadata']['total_interactions']
        }
        
        if task_index is not None:
            index['tasks'][task_index] = task_info
        else:
            index['tasks'].append(task_info)
        
        index['statistics']['total_tasks'] = len(index['tasks'])
        index['statistics']['active_tasks'] = sum(
            1 for t in index['tasks'] if t['status'] == 'in_progress'
        )
        index['statistics']['completed_tasks'] = sum(
            1 for t in index['tasks'] if t['status'] == 'completed'
        )
        index['statistics']['total_interactions'] = sum(
            t['interaction_count'] for t in index['tasks']
        )
        
        index['last_updated'] = self._get_current_time()
        
        self._save_json(self.index_file, index)
    
    def create_session(self, task_name: str, 
                      first_interaction: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """创建新的会话
        
        Args:
            task_name: 任务名称
            first_interaction: 第一个交互数据（可选）
            
        Returns:
            创建的会话数据
            
        Raises:
            FileExistsError: 如果会话已存在
        """
        task_id = self._sanitize_task_name(task_name)
        session_file = self.sessions_dir / f"{task_id}.json"
        
        if session_file.exists():
            return self.update_session(task_name, first_interaction)
        
        session_data = {
            "task_name": task_name,
            "task_id": task_id,
            "status": "in_progress",
            "created_at": self._get_current_time(),
            "updated_at": self._get_current_time(),
            "completed_at": None,
            "interactions": [],
            "metadata": {
                "total_interactions": 0,
                "files_modified": 0,
                "commands_run": 0,
                "tags": [],
                "last_interaction_id": 0
            }
        }
        
        if first_interaction:
            session_data['interactions'].append({
                "id": 1,
                "timestamp": self._get_current_time(),
                **first_interaction
            })
            session_data['metadata']['total_interactions'] = 1
            session_data['metadata']['last_interaction_id'] = 1
            session_data['metadata']['files_modified'] = len(
                first_interaction.get('files_changed', [])
            )
        
        self._save_json(session_file, session_data)
        self._update_index(task_name, task_id, session_data)
        
        return session_data
    
    def update_session(self, task_name: str, 
                      interaction_data: Dict[str, Any]) -> Dict[str, Any]:
        """增量更新会话
        
        Args:
            task_name: 任务名称
            interaction_data: 交互数据
            
        Returns:
            更新后的会话数据
        """
        task_id = self._sanitize_task_name(task_name)
        session_file = self.sessions_dir / f"{task_id}.json"
        
        if not session_file.exists():
            return self.create_session(task_name, interaction_data)
        
        session_data = self._load_json(session_file)
        
        new_interaction_id = session_data['metadata']['last_interaction_id'] + 1
        
        new_interaction = {
            "id": new_interaction_id,
            "timestamp": self._get_current_time(),
            **interaction_data
        }
        session_data['interactions'].append(new_interaction)
        
        session_data['updated_at'] = self._get_current_time()
        session_data['metadata']['total_interactions'] += 1
        session_data['metadata']['last_interaction_id'] = new_interaction_id
        session_data['metadata']['files_modified'] += len(
            interaction_data.get('files_changed', [])
        )
        
        self._save_json(session_file, session_data)
        self._update_index(task_name, task_id, session_data)
        
        return session_data
    
    def complete_session(self, task_name: str) -> Dict[str, Any]:
        """完成会话
        
        Args:
            task_name: 任务名称
            
        Returns:
            完成后的会话数据
            
        Raises:
            FileNotFoundError: 如果会话不存在
        """
        task_id = self._sanitize_task_name(task_name)
        session_file = self.sessions_dir / f"{task_id}.json"
        
        if not session_file.exists():
            raise FileNotFoundError(f"Session not found: {task_name}")
        
        session_data = self._load_json(session_file)
        
        session_data['status'] = 'completed'
        session_data['completed_at'] = self._get_current_time()
        session_data['updated_at'] = self._get_current_time()
        
        self._save_json(session_file, session_data)
        self._update_index(task_name, task_id, session_data)
        
        return session_data
    
    def get_session(self, task_name: str) -> Optional[Dict[str, Any]]:
        """获取会话
        
        Args:
            task_name: 任务名称
            
        Returns:
            会话数据，如果不存在则返回 None
        """
        task_id = self._sanitize_task_name(task_name)
        session_file = self.sessions_dir / f"{task_id}.json"
        
        if not session_file.exists():
            return None
        
        return self._load_json(session_file)
    
    def list_sessions(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """列出所有会话
        
        Args:
            status: 状态过滤（可选），可以是 'in_progress', 'completed', 'paused'
            
        Returns:
            会话列表
        """
        index = self._load_json(self.index_file)
        
        if status:
            return [t for t in index['tasks'] if t['status'] == status]
        
        return index['tasks']
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息
        
        Returns:
            统计信息字典
        """
        index = self._load_json(self.index_file)
        return index['statistics']
    
    def delete_session(self, task_name: str) -> bool:
        """删除会话
        
        Args:
            task_name: 任务名称
            
        Returns:
            是否成功删除
        """
        task_id = self._sanitize_task_name(task_name)
        session_file = self.sessions_dir / f"{task_id}.json"
        
        if not session_file.exists():
            return False
        
        session_file.unlink()
        
        index = self._load_json(self.index_file)
        index['tasks'] = [t for t in index['tasks'] if t['task_id'] != task_id]
        
        index['statistics']['total_tasks'] = len(index['tasks'])
        index['statistics']['active_tasks'] = sum(
            1 for t in index['tasks'] if t['status'] == 'in_progress'
        )
        index['statistics']['completed_tasks'] = sum(
            1 for t in index['tasks'] if t['status'] == 'completed'
        )
        index['statistics']['total_interactions'] = sum(
            t['interaction_count'] for t in index['tasks']
        )
        
        index['last_updated'] = self._get_current_time()
        
        self._save_json(self.index_file, index)
        
        return True
