# 贡献指南

感谢您对股票战役周期AI分析系统的关注！我们欢迎各种形式的贡献。

## 目录

- [行为准则](#行为准则)
- [如何贡献](#如何贡献)
- [开发流程](#开发流程)
- [代码规范](#代码规范)
- [提交规范](#提交规范)
- [问题报告](#问题报告)
- [功能请求](#功能请求)

---

## 行为准则

### 我们的承诺

为了营造开放和友好的环境，我们承诺：

- 尊重不同的观点和经验
- 接受建设性的批评
- 关注对社区最有利的事情
- 对其他社区成员表示同理心

### 不可接受的行为

- 使用性化的语言或图像
- 人身攻击或侮辱性评论
- 公开或私下骚扰
- 未经许可发布他人的私人信息
- 其他不道德或不专业的行为

---

## 如何贡献

### 贡献类型

我们欢迎以下类型的贡献：

1. **代码贡献**
   - 新功能开发
   - Bug修复
   - 性能优化
   - 代码重构

2. **文档贡献**
   - 改进现有文档
   - 添加示例和教程
   - 翻译文档
   - 修正错别字

3. **测试贡献**
   - 编写单元测试
   - 编写集成测试
   - 性能测试
   - 测试用例

4. **设计贡献**
   - UI/UX改进
   - 图标和图形
   - 界面优化

5. **其他贡献**
   - 问题报告
   - 功能建议
   - 代码审查
   - 社区支持

---

## 开发流程

### 1. 准备开发环境

```bash
# 1. Fork项目到您的GitHub账号

# 2. 克隆您的Fork
git clone https://github.com/YOUR_USERNAME/stock-campaign-analyzer.git
cd stock-campaign-analyzer

# 3. 添加上游仓库
git remote add upstream https://github.com/ORIGINAL_OWNER/stock-campaign-analyzer.git

# 4. 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 5. 安装依赖
pip install -r requirements.txt
pip install -r requirements-dev.txt  # 开发依赖

# 6. 安装pre-commit hooks
pre-commit install
```

### 2. 创建功能分支

```bash
# 从main分支创建新分支
git checkout main
git pull upstream main
git checkout -b feature/your-feature-name

# 分支命名规范：
# - feature/xxx  新功能
# - fix/xxx      Bug修复
# - docs/xxx     文档更新
# - refactor/xxx 代码重构
# - test/xxx     测试相关
```

### 3. 开发和测试

```bash
# 编写代码
# ...

# 运行测试
pytest tests/ -v

# 检查代码风格
flake8 src/
black src/ --check

# 类型检查
mypy src/

# 运行所有检查
make check  # 或 python run_checks.py
```

### 4. 提交代码

```bash
# 添加更改
git add .

# 提交（遵循提交规范）
git commit -m "feat: add new feature"

# 推送到您的Fork
git push origin feature/your-feature-name
```

### 5. 创建Pull Request

1. 访问您的Fork页面
2. 点击 "New Pull Request"
3. 选择您的功能分支
4. 填写PR描述（使用模板）
5. 提交PR

### 6. 代码审查

- 维护者会审查您的代码
- 根据反馈进行修改
- 所有检查通过后会被合并

---

## 代码规范

### Python代码风格

遵循 **PEP 8** 规范：

```python
# 好的示例 ✅
def calculate_moving_average(
    data: pd.Series,
    window: int = 20,
    min_periods: Optional[int] = None
) -> pd.Series:
    """
    计算移动平均
    
    Args:
        data: 输入数据序列
        window: 窗口大小
        min_periods: 最小有效期数
        
    Returns:
        移动平均序列
    """
    return data.rolling(
        window=window,
        min_periods=min_periods or window
    ).mean()

# 不好的示例 ❌
def calcMA(d,w=20,m=None):
    return d.rolling(window=w,min_periods=m or w).mean()
```

### 命名约定

- **类名**: `PascalCase`
- **函数名**: `snake_case`
- **常量**: `UPPER_SNAKE_CASE`
- **私有方法**: `_leading_underscore`

### 文档字符串

使用Google风格：

```python
def function_name(param1: str, param2: int) -> bool:
    """
    简短描述（一行）
    
    详细描述（可选，多行）
    
    Args:
        param1: 参数1的描述
        param2: 参数2的描述
        
    Returns:
        返回值的描述
        
    Raises:
        ValueError: 什么情况下抛出
        
    Example:
        >>> function_name("test", 42)
        True
    """
    pass
```

### 类型注解

```python
from typing import List, Dict, Optional, Tuple

def process_data(
    data: pd.DataFrame,
    config: Dict[str, Any],
    cache: Optional[Cache] = None
) -> Tuple[np.ndarray, List[str]]:
    """处理数据"""
    pass
```

### 导入顺序

```python
# 1. 标准库
import os
import sys
from typing import List, Dict

# 2. 第三方库
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

# 3. 本地模块
from src.utils.log_manager import LogManager
from src.data.data_fetcher import DataManager
```

---

## 提交规范

### 提交信息格式

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Type类型

- `feat`: 新功能
- `fix`: Bug修复
- `docs`: 文档更新
- `style`: 代码格式（不影响功能）
- `refactor`: 重构
- `test`: 测试相关
- `chore`: 构建/工具变更
- `perf`: 性能优化

### 示例

```
feat(bridge): 添加DeepSeek API支持

- 实现DeepSeek API调用
- 添加配置选项
- 更新文档

Closes #123
```

```
fix(hmm): 修复模型训练收敛问题

修复了当数据量较小时模型无法收敛的问题。
增加了最小数据量检查。

Fixes #456
```

### 提交最佳实践

- ✅ 每个提交只做一件事
- ✅ 提交信息清晰明确
- ✅ 提交前运行测试
- ✅ 保持提交历史整洁
- ❌ 不要提交调试代码
- ❌ 不要提交大文件
- ❌ 不要提交敏感信息

---

## 问题报告

### 报告Bug

使用GitHub Issues报告Bug，请包含：

1. **问题描述**
   - 清晰简洁的描述
   - 预期行为 vs 实际行为

2. **复现步骤**
   ```
   1. 进入'...'
   2. 点击'...'
   3. 滚动到'...'
   4. 看到错误
   ```

3. **环境信息**
   - 操作系统: [如 Windows 11]
   - Python版本: [如 3.11.5]
   - 项目版本: [如 v0.8.0]

4. **日志和截图**
   - 错误日志
   - 截图（如适用）
   - 堆栈跟踪

5. **其他信息**
   - 可能的原因
   - 尝试过的解决方案

### Issue模板

```markdown
**Bug描述**
简要描述bug

**复现步骤**
1. ...
2. ...
3. ...

**预期行为**
应该发生什么

**实际行为**
实际发生了什么

**环境**
- OS: [如 Windows 11]
- Python: [如 3.11.5]
- 版本: [如 v0.8.0]

**日志**
```
粘贴相关日志
```

**截图**
如果适用，添加截图

**其他信息**
任何其他相关信息
```

---

## 功能请求

### 提出新功能

使用GitHub Issues提出功能请求：

1. **功能描述**
   - 清晰描述想要的功能
   - 解释为什么需要这个功能

2. **使用场景**
   - 谁会使用这个功能
   - 在什么情况下使用

3. **建议实现**
   - 如何实现（可选）
   - 参考示例（可选）

4. **替代方案**
   - 考虑过的其他方案
   - 为什么选择这个方案

### 功能请求模板

```markdown
**功能描述**
简要描述想要的功能

**使用场景**
描述使用场景和用户故事

**建议实现**
如何实现这个功能（可选）

**替代方案**
考虑过的其他方案

**其他信息**
任何其他相关信息
```

---

## Pull Request指南

### PR检查清单

提交PR前，请确保：

- [ ] 代码符合项目规范
- [ ] 添加了必要的测试
- [ ] 所有测试通过
- [ ] 更新了相关文档
- [ ] 提交信息符合规范
- [ ] 没有合并冲突
- [ ] 代码已经过自我审查

### PR描述模板

```markdown
## 变更类型
- [ ] Bug修复
- [ ] 新功能
- [ ] 文档更新
- [ ] 代码重构
- [ ] 性能优化
- [ ] 其他

## 变更描述
简要描述这个PR的变更

## 相关Issue
Closes #123
Fixes #456

## 测试
描述如何测试这些变更

## 截图
如果适用，添加截图

## 检查清单
- [ ] 代码符合规范
- [ ] 添加了测试
- [ ] 测试通过
- [ ] 更新了文档
- [ ] 自我审查完成
```

### 代码审查

审查者会检查：

- 代码质量和可读性
- 测试覆盖率
- 文档完整性
- 性能影响
- 安全问题
- 向后兼容性

---

## 开发工具

### 推荐IDE

- **VS Code** (推荐)
  - Python扩展
  - Pylance
  - GitLens
  - Black Formatter

- **PyCharm**
  - Professional或Community版本

### 有用的命令

```bash
# 运行测试
make test

# 代码格式化
make format

# 代码检查
make lint

# 类型检查
make typecheck

# 生成文档
make docs

# 清理缓存
make clean
```

### Git Hooks

项目使用pre-commit hooks：

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/psf/black
    rev: 23.3.0
    hooks:
      - id: black
  
  - repo: https://github.com/pycqa/flake8
    rev: 6.0.0
    hooks:
      - id: flake8
  
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.3.0
    hooks:
      - id: mypy
```

---

## 社区

### 交流渠道

- **GitHub Issues**: Bug报告和功能请求
- **GitHub Discussions**: 一般讨论和问答
- **邮件列表**: 重要公告
- **微信群**: 日常交流（联系管理员加入）

### 获取帮助

- 查看[文档](docs/)
- 搜索[已有Issues](https://github.com/OWNER/REPO/issues)
- 在[Discussions](https://github.com/OWNER/REPO/discussions)提问
- 联系维护者

---

## 许可证

贡献的代码将采用与项目相同的[MIT许可证](LICENSE)。

提交PR即表示您同意：
- 您的贡献将采用MIT许可证
- 您拥有贡献代码的权利
- 您的贡献不侵犯他人权利

---

## 致谢

感谢所有贡献者！

您的贡献将被记录在：
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- GitHub贡献者页面
- 发布说明

---

## 联系方式

- **项目主页**: https://github.com/OWNER/REPO
- **邮件**: dev@example.com
- **维护者**: @maintainer

---

**感谢您的贡献！** 🎉

每一个贡献都让这个项目变得更好。
