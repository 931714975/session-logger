# Session Logger

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

一个灵活的会话记录和管理工具，支持增量更新、自动记录和跨会话查询。适用于 AI 助手对话记录、任务跟踪、开发日志等场景。

## ✨ 特性

- 📝 **会话管理** - 按任务名组织会话，支持创建、更新、完成和删除
- 🔄 **增量更新** - 自动追加交互记录，无需手动管理文件
- 🔍 **跨会话搜索** - 支持按任务名、消息内容、文件路径等维度搜索
- 📊 **统计分析** - 自动统计任务数量、交互次数等信息
- 🛠️ **命令行工具** - 提供完整的 CLI 接口，方便集成到各种工作流
- 🔌 **易于集成** - 纯 Python 实现，无外部依赖，可作为库使用

## 📦 安装

### 从 PyPI 安装（推荐）

```bash
pip install session-logger
```

### 从源码安装

```bash
git clone https://github.com/your-username/session-logger.git
cd session-logger
pip install -e .
```

## 🚀 快速开始

### 命令行使用

```bash
# 开始新任务
session-logger start "用户登录功能开发" --message "开始开发登录功能"

# 记录交互
session-logger record --message "添加表单验证" --actions "创建组件,编写测试" --files "login.py,test_login.py"

# 查看状态
session-logger status

# 搜索会话
session-logger search "登录"

# 列出所有会话
session-logger list

# 结束任务
session-logger end --summary "完成登录功能开发"
```

### Python API 使用

```python
from session_logger import SessionManager, AutoLogger, SessionIndexer

# 使用会话管理器
manager = SessionManager()

# 创建会话
session = manager.create_session(
    "用户登录功能开发",
    {
        "user_message": "开始开发登录功能",
        "ai_actions": ["创建项目结构", "编写基础代码"],
        "files_changed": ["login.py", "auth.py"],
        "summary": "开始登录功能开发"
    }
)

# 增量更新
session = manager.update_session(
    "用户登录功能开发",
    {
        "user_message": "添加表单验证",
        "ai_actions": ["创建表单组件", "添加验证逻辑"],
        "files_changed": ["forms.py", "validators.py"],
        "summary": "完成表单验证功能"
    }
)

# 完成会话
session = manager.complete_session("用户登录功能开发")

# 使用自动记录器
logger = AutoLogger()

# 开始任务
logger.start_task("API 开发", "开始开发 REST API")

# 记录交互（自动追加到当前任务）
logger.record_interaction(
    user_message="添加用户 API",
    ai_actions=["创建路由", "编写控制器"],
    files_changed=["routes/user.py", "controllers/user.py"]
)

# 结束任务
logger.end_task("完成 API 开发")

# 使用索引查询器
indexer = SessionIndexer()

# 搜索
results = indexer.search("登录", search_type="all")
for r in results:
    print(f"{r['type']}: {r}")

# 获取最近交互
recent = indexer.get_recent_interactions(10)

# 获取文件修改历史
history = indexer.get_file_history("login.py")
```

## 📖 文档

### 数据结构

#### 会话文件格式

每个会话存储为 JSON 文件，位于 `data/sessions/` 目录：

```json
{
  "task_name": "用户登录功能开发",
  "task_id": "用户登录功能开发",
  "status": "in_progress",
  "created_at": "2025-02-22T10:00:00+08:00",
  "updated_at": "2025-02-22T11:30:00+08:00",
  "completed_at": null,
  "interactions": [
    {
      "id": 1,
      "timestamp": "2025-02-22T10:00:05+08:00",
      "user_message": "开始开发登录功能",
      "ai_actions": ["创建项目结构"],
      "files_changed": ["login.py"],
      "summary": "开始登录功能开发"
    }
  ],
  "metadata": {
    "total_interactions": 1,
    "files_modified": 1,
    "commands_run": 0,
    "tags": [],
    "last_interaction_id": 1
  }
}
```

#### 索引文件格式

`data/index.json` 存储所有会话的索引和统计信息：

```json
{
  "tasks": [
    {
      "task_name": "用户登录功能开发",
      "task_id": "用户登录功能开发",
      "file_path": "sessions/用户登录功能开发.json",
      "status": "in_progress",
      "created_at": "2025-02-22T10:00:00+08:00",
      "updated_at": "2025-02-22T11:30:00+08:00",
      "interaction_count": 3
    }
  ],
  "statistics": {
    "total_tasks": 1,
    "active_tasks": 1,
    "completed_tasks": 0,
    "total_interactions": 3
  },
  "last_updated": "2025-02-22T11:30:00+08:00",
  "version": "1.0.0"
}
```

### API 参考

#### SessionManager

会话管理器，负责会话的 CRUD 操作。

| 方法 | 说明 |
|------|------|
| `create_session(task_name, first_interaction)` | 创建新会话 |
| `update_session(task_name, interaction_data)` | 增量更新会话 |
| `complete_session(task_name)` | 完成会话 |
| `get_session(task_name)` | 获取会话 |
| `list_sessions(status)` | 列出会话（可选状态过滤） |
| `get_statistics()` | 获取统计信息 |
| `delete_session(task_name)` | 删除会话 |

#### AutoLogger

自动记录器，提供便捷的记录接口。

| 方法 | 说明 |
|------|------|
| `start_task(task_name, first_message)` | 开始新任务 |
| `record_interaction(user_message, ai_actions, files_changed, summary)` | 记录交互 |
| `queue_interaction(...)` | 将交互加入待记录队列 |
| `flush_pending()` | 刷新待记录队列 |
| `end_task(summary)` | 结束任务 |
| `pause_task()` | 暂停任务 |
| `resume_task(task_name)` | 恢复任务 |
| `get_status()` | 获取当前状态 |
| `toggle_auto_record(enabled)` | 切换自动记录开关 |

#### SessionIndexer

会话索引查询器，提供跨会话搜索功能。

| 方法 | 说明 |
|------|------|
| `search(query, search_type, limit)` | 搜索会话记录 |
| `get_task_interactions(task_name)` | 获取任务的所有交互 |
| `get_recent_interactions(limit)` | 获取最近的交互 |
| `get_file_history(file_path)` | 获取文件修改历史 |
| `get_statistics()` | 获取统计信息 |
| `rebuild_index()` | 重建搜索索引 |

## 🔧 高级用法

### 自定义存储目录

```python
from session_logger import SessionManager

# 使用自定义目录
manager = SessionManager(base_dir="/path/to/custom/data")
```

### 批量记录

```python
from session_logger import AutoLogger

logger = AutoLogger()
logger.start_task("批量任务", "开始批量处理")

# 将多个交互加入队列
for i in range(10):
    logger.queue_interaction(
        user_message=f"处理第 {i+1} 项",
        ai_actions=[f"操作{i+1}"],
        files_changed=[f"file{i+1}.py"]
    )

# 一次性刷新
logger.flush_pending()
logger.end_task()
```

### 与 AI 助手集成

```python
from session_logger import AutoLogger

logger = AutoLogger()

def on_user_message(message: str, ai_response: str, files_changed: list):
    """当用户发送消息时调用"""
    logger.record_interaction(
        user_message=message,
        ai_actions=[ai_response],
        files_changed=files_changed
    )

def on_task_start(task_name: str):
    """当任务开始时调用"""
    logger.start_task(task_name)

def on_task_end(summary: str):
    """当任务结束时调用"""
    logger.end_task(summary)
```

## 🤝 贡献

欢迎贡献！请查看 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

感谢所有贡献者的支持！
