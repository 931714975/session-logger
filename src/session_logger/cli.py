#!/usr/bin/env python3
"""
Session Logger CLI - 命令行工具

提供命令行接口来管理会话记录。
"""

import argparse
import sys
from pathlib import Path

from session_logger import SessionManager, AutoLogger, SessionIndexer


def cmd_start(args):
    """开始新任务"""
    logger = AutoLogger(args.base_dir)
    result = logger.start_task(args.task, args.message)
    print(f"✅ 开始任务: {result['task_name']}")


def cmd_record(args):
    """记录交互"""
    logger = AutoLogger(args.base_dir)
    
    if not args.message:
        print("❌ 请提供 --message 参数")
        return
    
    actions = args.actions.split(",") if args.actions else []
    files = args.files.split(",") if args.files else []
    
    result = logger.record_interaction(
        args.message,
        actions,
        files,
        args.summary
    )
    print(f"✅ 记录交互: {result['task_name']} #{result['metadata']['total_interactions']}")


def cmd_end(args):
    """结束任务"""
    logger = AutoLogger(args.base_dir)
    result = logger.end_task(args.summary)
    
    if result:
        print(f"✅ 结束任务: {result['task_name']}")
    else:
        print("⚠️ 没有正在进行的任务")


def cmd_pause(args):
    """暂停任务"""
    logger = AutoLogger(args.base_dir)
    task = logger.pause_task()
    
    if task:
        print(f"⏸️ 暂停任务: {task}")
    else:
        print("⚠️ 没有正在进行的任务")


def cmd_resume(args):
    """恢复任务"""
    logger = AutoLogger(args.base_dir)
    task = logger.resume_task(args.task)
    
    if task:
        print(f"▶️ 恢复任务: {task}")
    else:
        print("⚠️ 没有可恢复的任务")


def cmd_status(args):
    """查看状态"""
    logger = AutoLogger(args.base_dir)
    status = logger.get_status()
    
    print("📊 当前状态:")
    print(f"  当前任务: {status['current_task'] or '无'}")
    print(f"  待记录: {status['pending_count']} 条")
    print(f"  自动记录: {'开启' if status['auto_record_enabled'] else '关闭'}")
    print(f"  最后记录: {status['last_record_time'] or '无'}")
    print(f"\n📈 统计:")
    stats = status['statistics']
    print(f"  总任务: {stats['total_tasks']}")
    print(f"  活跃任务: {stats['active_tasks']}")
    print(f"  已完成: {stats['completed_tasks']}")


def cmd_list(args):
    """列出会话"""
    manager = SessionManager(args.base_dir)
    sessions = manager.list_sessions(args.status)
    
    if not sessions:
        print("📋 没有找到会话")
        return
    
    print(f"📋 会话列表 ({len(sessions)} 个):")
    for session in sessions:
        status_emoji = {
            'in_progress': '🔄',
            'completed': '✅',
            'paused': '⏸️'
        }.get(session['status'], '❓')
        
        print(f"  {status_emoji} {session['task_name']}")
        print(f"     状态: {session['status']}, 交互: {session['interaction_count']} 次")


def cmd_search(args):
    """搜索会话"""
    indexer = SessionIndexer(args.base_dir)
    results = indexer.search(args.query, args.search_type, args.limit)
    
    if not results:
        print(f"🔍 没有找到匹配 '{args.query}' 的结果")
        return
    
    print(f"🔍 搜索结果 ({len(results)} 条):")
    for r in results:
        if r["type"] == "task":
            print(f"  📋 [{r['status']}] {r['task_name']} ({r['interaction_count']} 次交互)")
        elif r["type"] == "interaction":
            print(f"  💬 {r['task_name']} #{r['interaction_id']}: {r['user_message']}")
        elif r["type"] == "file":
            print(f"  📄 {r['file_path']} (任务: {r['task_name']})")


def cmd_recent(args):
    """查看最近交互"""
    indexer = SessionIndexer(args.base_dir)
    results = indexer.get_recent_interactions(args.limit)
    
    if not results:
        print("📜 没有找到最近的交互")
        return
    
    print(f"📜 最近 {len(results)} 条交互:")
    for r in results:
        print(f"  [{r['timestamp'][:10]}] {r['task_name']}: {r['user_message'][:50]}")


def cmd_file_history(args):
    """查看文件历史"""
    indexer = SessionIndexer(args.base_dir)
    results = indexer.get_file_history(args.file)
    
    if not results:
        print(f"📁 没有找到文件 '{args.file}' 的修改历史")
        return
    
    print(f"📁 文件历史 {args.file}:")
    for r in results:
        print(f"  任务: {r['task_name']}, 交互 #{r['interaction_id']}")


def cmd_rebuild_index(args):
    """重建索引"""
    indexer = SessionIndexer(args.base_dir)
    indexer.rebuild_index()
    print("✅ 搜索索引已重建")


def cmd_delete(args):
    """删除会话"""
    manager = SessionManager(args.base_dir)
    success = manager.delete_session(args.task)
    
    if success:
        print(f"🗑️ 已删除会话: {args.task}")
    else:
        print(f"❌ 未找到会话: {args.task}")


def main():
    parser = argparse.ArgumentParser(
        description="Session Logger - 会话记录器命令行工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 开始新任务
  session-logger start "用户登录功能开发" --message "开始开发登录功能"
  
  # 记录交互
  session-logger record --message "添加表单验证" --actions "创建组件,编写测试" --files "login.py"
  
  # 查看状态
  session-logger status
  
  # 搜索会话
  session-logger search "登录"
  
  # 列出所有会话
  session-logger list
  
  # 结束任务
  session-logger end --summary "完成登录功能开发"
        """
    )
    
    parser.add_argument(
        "--base-dir",
        type=str,
        help="数据存储目录（默认: ./data）"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="可用命令")
    
    # start 命令
    start_parser = subparsers.add_parser("start", help="开始新任务")
    start_parser.add_argument("task", type=str, help="任务名称")
    start_parser.add_argument("--message", type=str, help="第一条消息")
    
    # record 命令
    record_parser = subparsers.add_parser("record", help="记录交互")
    record_parser.add_argument("--message", type=str, required=True, help="用户消息")
    record_parser.add_argument("--actions", type=str, help="AI操作（逗号分隔）")
    record_parser.add_argument("--files", type=str, help="修改的文件（逗号分隔）")
    record_parser.add_argument("--summary", type=str, help="交互摘要")
    
    # end 命令
    end_parser = subparsers.add_parser("end", help="结束任务")
    end_parser.add_argument("--summary", type=str, help="任务总结")
    
    # pause 命令
    subparsers.add_parser("pause", help="暂停任务")
    
    # resume 命令
    resume_parser = subparsers.add_parser("resume", help="恢复任务")
    resume_parser.add_argument("--task", type=str, help="任务名称（可选）")
    
    # status 命令
    subparsers.add_parser("status", help="查看当前状态")
    
    # list 命令
    list_parser = subparsers.add_parser("list", help="列出会话")
    list_parser.add_argument("--status", type=str, choices=["in_progress", "completed", "paused"], help="按状态过滤")
    
    # search 命令
    search_parser = subparsers.add_parser("search", help="搜索会话")
    search_parser.add_argument("query", type=str, help="搜索关键词")
    search_parser.add_argument("--search-type", type=str, default="all", 
                              choices=["all", "task", "message", "file"],
                              help="搜索类型")
    search_parser.add_argument("--limit", type=int, default=20, help="返回结果数量限制")
    
    # recent 命令
    recent_parser = subparsers.add_parser("recent", help="查看最近交互")
    recent_parser.add_argument("--limit", type=int, default=10, help="返回数量限制")
    
    # file-history 命令
    file_history_parser = subparsers.add_parser("file-history", help="查看文件修改历史")
    file_history_parser.add_argument("file", type=str, help="文件路径")
    
    # rebuild-index 命令
    subparsers.add_parser("rebuild-index", help="重建搜索索引")
    
    # delete 命令
    delete_parser = subparsers.add_parser("delete", help="删除会话")
    delete_parser.add_argument("task", type=str, help="任务名称")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    cmd_map = {
        "start": cmd_start,
        "record": cmd_record,
        "end": cmd_end,
        "pause": cmd_pause,
        "resume": cmd_resume,
        "status": cmd_status,
        "list": cmd_list,
        "search": cmd_search,
        "recent": cmd_recent,
        "file-history": cmd_file_history,
        "rebuild-index": cmd_rebuild_index,
        "delete": cmd_delete
    }
    
    cmd_func = cmd_map.get(args.command)
    if cmd_func:
        cmd_func(args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
