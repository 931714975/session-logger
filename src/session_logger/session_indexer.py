"""
Session Indexer - 会话索引查询器

提供跨会话的快速查询和搜索功能。
"""

import json
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Optional, List, Dict, Any

from .session_manager import SessionManager


class SessionIndexer:
    """会话索引查询器
    
    提供跨会话的快速查询和搜索功能，支持按任务名、消息内容、文件路径等维度搜索。
    
    Attributes:
        manager: 会话管理器实例
        index_file: 索引文件路径
    """
    
    def __init__(self, base_dir: Optional[str] = None):
        """初始化会话索引查询器
        
        Args:
            base_dir: 数据存储的基础目录
        """
        self.manager = SessionManager(base_dir)
        self.index_file = self.manager.base_dir / "search_index.json"
        self._build_index_if_needed()
    
    def _build_index_if_needed(self) -> None:
        """如果需要则构建搜索索引"""
        if self.index_file.exists():
            index = self._load_index()
            index_time = index.get("built_at", "")
            sessions = list(self.manager.sessions_dir.glob("*.json"))
            
            if sessions:
                latest_mtime = max(s.stat().st_mtime for s in sessions)
                index_mtime = datetime.fromisoformat(index_time.replace('+08:00', '')).timestamp()
                if latest_mtime > index_mtime:
                    self._rebuild_index()
        else:
            self._rebuild_index()
    
    def _load_index(self) -> Dict[str, Any]:
        """加载索引
        
        Returns:
            索引字典
        """
        with open(self.index_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _save_index(self, index: Dict[str, Any]) -> None:
        """保存索引
        
        Args:
            index: 索引字典
        """
        with open(self.index_file, 'w', encoding='utf-8') as f:
            json.dump(index, f, ensure_ascii=False, indent=2)
    
    def _rebuild_index(self) -> None:
        """重建索引"""
        index = {
            "built_at": datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%dT%H:%M:%S+08:00"),
            "tasks": [],
            "keywords": {},
            "files": {},
            "timeline": []
        }
        
        for session_file in self.manager.sessions_dir.glob("*.json"):
            if session_file.name in ["index.json", "search_index.json"]:
                continue
            
            try:
                session = self.manager._load_json(session_file)
                
                task_entry = {
                    "task_name": session["task_name"],
                    "task_id": session["task_id"],
                    "status": session["status"],
                    "interaction_count": session["metadata"]["total_interactions"],
                    "created_at": session["created_at"],
                    "updated_at": session["updated_at"]
                }
                index["tasks"].append(task_entry)
                
                for interaction in session.get("interactions", []):
                    entry = {
                        "task_name": session["task_name"],
                        "task_id": session["task_id"],
                        "interaction_id": interaction["id"],
                        "timestamp": interaction["timestamp"],
                        "user_message": interaction["user_message"],
                        "summary": interaction.get("summary", "")
                    }
                    index["timeline"].append(entry)
                    
                    for word in self._extract_keywords(interaction["user_message"]):
                        if word not in index["keywords"]:
                            index["keywords"][word] = []
                        index["keywords"][word].append({
                            "task_name": session["task_name"],
                            "interaction_id": interaction["id"]
                        })
                    
                    for file_path in interaction.get("files_changed", []):
                        if file_path not in index["files"]:
                            index["files"][file_path] = []
                        index["files"][file_path].append({
                            "task_name": session["task_name"],
                            "interaction_id": interaction["id"]
                        })
                
            except Exception as e:
                print(f"Error indexing {session_file}: {e}")
        
        index["timeline"].sort(key=lambda x: x["timestamp"], reverse=True)
        
        self._save_index(index)
    
    def _extract_keywords(self, text: str) -> List[str]:
        """提取关键词
        
        Args:
            text: 文本内容
            
        Returns:
            关键词列表
        """
        words = re.findall(r'[\u4e00-\u9fa5]+|[a-zA-Z]+', text.lower())
        return [w for w in words if len(w) >= 2]
    
    def search(
        self,
        query: str,
        search_type: str = "all",
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """搜索会话记录
        
        Args:
            query: 搜索关键词
            search_type: 搜索类型 (all, task, message, file)
            limit: 返回结果数量限制
            
        Returns:
            匹配的结果列表
        """
        index = self._load_index()
        results = []
        
        query_lower = query.lower()
        
        if search_type in ["all", "task"]:
            for task in index["tasks"]:
                if query_lower in task["task_name"].lower():
                    results.append({
                        "type": "task",
                        "task_name": task["task_name"],
                        "status": task["status"],
                        "interaction_count": task["interaction_count"],
                        "match": "task_name"
                    })
        
        if search_type in ["all", "message"]:
            for entry in index["timeline"]:
                if query_lower in entry["user_message"].lower() or \
                   query_lower in entry.get("summary", "").lower():
                    results.append({
                        "type": "interaction",
                        "task_name": entry["task_name"],
                        "interaction_id": entry["interaction_id"],
                        "timestamp": entry["timestamp"],
                        "user_message": entry["user_message"][:100],
                        "match": "message"
                    })
        
        if search_type in ["all", "file"]:
            for file_path, refs in index["files"].items():
                if query_lower in file_path.lower():
                    for ref in refs:
                        results.append({
                            "type": "file",
                            "task_name": ref["task_name"],
                            "interaction_id": ref["interaction_id"],
                            "file_path": file_path,
                            "match": "file"
                        })
        
        return results[:limit]
    
    def get_task_interactions(self, task_name: str) -> List[Dict[str, Any]]:
        """获取指定任务的所有交互
        
        Args:
            task_name: 任务名称
            
        Returns:
            交互列表
        """
        index = self._load_index()
        
        return [
            entry for entry in index["timeline"]
            if entry["task_name"] == task_name
        ]
    
    def get_recent_interactions(self, limit: int = 10) -> List[Dict[str, Any]]:
        """获取最近的交互
        
        Args:
            limit: 返回数量限制
            
        Returns:
            最近的交互列表
        """
        index = self._load_index()
        return index["timeline"][:limit]
    
    def get_file_history(self, file_path: str) -> List[Dict[str, Any]]:
        """获取文件修改历史
        
        Args:
            file_path: 文件路径
            
        Returns:
            文件修改历史列表
        """
        index = self._load_index()
        return index["files"].get(file_path, [])
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息
        
        Returns:
            统计信息字典
        """
        index = self._load_index()
        
        return {
            "total_tasks": len(index["tasks"]),
            "total_interactions": len(index["timeline"]),
            "total_keywords": len(index["keywords"]),
            "total_files_tracked": len(index["files"]),
            "built_at": index["built_at"]
        }
    
    def rebuild_index(self) -> None:
        """重建搜索索引"""
        self._rebuild_index()
