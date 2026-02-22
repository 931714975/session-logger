"""
示例：基本使用

演示 Session Logger 的基本功能。
"""

from session_logger import SessionManager, AutoLogger, SessionIndexer


def example_session_manager():
    """会话管理器示例"""
    print("=== 会话管理器示例 ===")
    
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
    print(f"创建会话: {session['task_name']}")
    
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
    print(f"更新会话: 交互次数 {session['metadata']['total_interactions']}")
    
    # 获取会话
    session = manager.get_session("用户登录功能开发")
    print(f"获取会话: {session['task_name']}")
    
    # 完成会话
    session = manager.complete_session("用户登录功能开发")
    print(f"完成会话: {session['status']}")
    
    # 获取统计信息
    stats = manager.get_statistics()
    print(f"统计信息: {stats}")
    print()


def example_auto_logger():
    """自动记录器示例"""
    print("=== 自动记录器示例 ===")
    
    logger = AutoLogger()
    
    # 开始任务
    logger.start_task("API 开发", "开始开发 REST API")
    print("开始任务: API 开发")
    
    # 记录交互
    logger.record_interaction(
        user_message="添加用户 API",
        ai_actions=["创建路由", "编写控制器"],
        files_changed=["routes/user.py", "controllers/user.py"]
    )
    print("记录交互: 添加用户 API")
    
    logger.record_interaction(
        user_message="添加认证中间件",
        ai_actions=["创建中间件", "添加 JWT 验证"],
        files_changed=["middleware/auth.py"]
    )
    print("记录交互: 添加认证中间件")
    
    # 查看状态
    status = logger.get_status()
    print(f"当前状态: {status['current_task']}")
    
    # 结束任务
    logger.end_task("完成 API 开发")
    print("结束任务: API 开发")
    print()


def example_session_indexer():
    """会话索引查询器示例"""
    print("=== 会话索引查询器示例 ===")
    
    indexer = SessionIndexer()
    
    # 搜索
    results = indexer.search("登录", search_type="all")
    print(f"搜索 '登录': 找到 {len(results)} 条结果")
    for r in results:
        print(f"  {r['type']}: {r}")
    
    # 获取最近交互
    recent = indexer.get_recent_interactions(5)
    print(f"\n最近交互 ({len(recent)} 条):")
    for r in recent:
        print(f"  [{r['timestamp'][:10]}] {r['task_name']}: {r['user_message'][:50]}")
    
    # 获取统计信息
    stats = indexer.get_statistics()
    print(f"\n索引统计: {stats}")
    print()


def example_integration():
    """与 AI 助手集成示例"""
    print("=== AI 助手集成示例 ===")
    
    logger = AutoLogger()
    
    def on_user_message(message: str, ai_response: str, files_changed: list = None):
        """当用户发送消息时调用"""
        logger.record_interaction(
            user_message=message,
            ai_actions=[ai_response],
            files_changed=files_changed or [],
            summary=message[:50]
        )
    
    def on_task_start(task_name: str, first_message: str = None):
        """当任务开始时调用"""
        logger.start_task(task_name, first_message)
    
    def on_task_end(summary: str = None):
        """当任务结束时调用"""
        logger.end_task(summary)
    
    # 模拟对话流程
    on_task_start("数据分析项目", "开始数据分析项目")
    
    on_user_message(
        "帮我分析销售数据",
        "创建数据分析脚本，生成可视化图表",
        ["analysis.py", "charts.py"]
    )
    
    on_user_message(
        "添加预测模型",
        "实现机器学习预测模型",
        ["model.py", "predict.py"]
    )
    
    on_task_end("完成数据分析项目")
    
    print("模拟对话流程完成")
    print()


if __name__ == "__main__":
    example_session_manager()
    example_auto_logger()
    example_session_indexer()
    example_integration()
