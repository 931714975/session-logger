# Contributing to Session Logger

感谢您对 Session Logger 项目的关注！我们欢迎任何形式的贡献。

## 🤝 如何贡献

### 报告问题

如果您发现了 bug 或有功能建议，请：

1. 检查 [Issues](https://github.com/your-username/session-logger/issues) 是否已有相关问题
2. 如果没有，创建新的 Issue，包含：
   - 清晰的标题
   - 详细的问题描述
   - 复现步骤（如果是 bug）
   - 预期行为
   - 环境信息（Python 版本、操作系统等）

### 提交代码

#### 开发环境设置

```bash
# 克隆仓库
git clone https://github.com/your-username/session-logger.git
cd session-logger

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest

# 运行代码检查
black src/
flake8 src/
mypy src/
```

#### 代码风格

我们使用以下工具来保持代码质量：

- **Black** - 代码格式化
- **Flake8** - 代码检查
- **MyPy** - 类型检查

提交代码前请确保：

```bash
# 格式化代码
black src/

# 检查代码
flake8 src/

# 类型检查
mypy src/

# 运行测试
pytest
```

#### 提交 Pull Request

1. Fork 仓库
2. 创建功能分支：`git checkout -b feature/your-feature-name`
3. 提交更改：`git commit -m 'Add some feature'`
4. 推送到分支：`git push origin feature/your-feature-name`
5. 创建 Pull Request

#### 提交信息规范

使用清晰的提交信息：

```
feat: 添加新功能
fix: 修复 bug
docs: 更新文档
style: 代码格式调整
refactor: 代码重构
test: 添加测试
chore: 构建/工具链相关
```

## 📝 文档

如果您想改进文档：

- Markdown 文件位于项目根目录
- API 文档使用 docstring 格式
- 确保示例代码可以运行

## 🧪 测试

添加新功能时，请添加相应的测试：

```python
# tests/test_session_manager.py
import pytest
from session_logger import SessionManager

def test_create_session():
    manager = SessionManager()
    session = manager.create_session("测试任务", {
        "user_message": "测试消息",
        "ai_actions": [],
        "files_changed": [],
        "summary": "测试"
    })
    
    assert session['task_name'] == "测试任务"
    assert session['status'] == "in_progress"
```

运行测试：

```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/test_session_manager.py

# 查看覆盖率
pytest --cov=session_logger
```

## 📋 代码审查

提交 PR 后，我们会：

1. 检查代码风格
2. 运行测试
3. 审查代码逻辑
4. 可能要求修改

请保持耐心，我们会尽快回复。

## 🎯 贡献方向

我们欢迎以下方向的贡献：

- 新功能
- 性能优化
- Bug 修复
- 文档改进
- 测试覆盖
- 示例代码

## 📧 联系方式

如有问题，请：

- 创建 Issue
- 发送邮件：your-email@example.com
- 加入讨论组：[链接]

## 🙏 致谢

感谢所有贡献者的支持！

## 📄 许可

贡献的代码将采用 MIT 许可证。
