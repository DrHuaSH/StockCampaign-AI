# 测试指南

## 📋 概述

本项目包含完整的单元测试套件，覆盖所有核心模块。测试使用pytest框架编写。

## 🧪 测试文件列表

### 已有测试
- `test_basic.py` - 基础功能测试
- `test_infrastructure.py` - 基础设施测试（配置、日志、数据库）
- `test_core_modules.py` - 核心模块测试（数据获取、特征工程）
- `test_core_engine.py` - 核心引擎测试（HMM模型）
- `test_stage_analysis.py` - 阶段分析测试
- `test_performance.py` - 性能基准测试
- `test_web_interface.py` - Web界面测试

### 新增测试（任务23.1）
- `test_task_classifier.py` - 任务分类器测试
- `test_llm_processor.py` - 本地LLM处理器测试
- `test_visualization.py` - 可视化模块测试
- `test_watchlist.py` - 监控列表管理测试
- `test_batch_analyzer.py` - 批量分析器测试
- `test_backup.py` - 备份管理器测试
- `test_cache.py` - 缓存管理器测试

## 🚀 快速开始

### 1. 安装测试依赖

```bash
pip install pytest pytest-cov
```

### 2. 运行所有测试

```bash
# 方法1: 使用pytest直接运行
pytest tests/ -v

# 方法2: 使用测试脚本
python run_tests.py
```

### 3. 运行特定测试文件

```bash
# 使用pytest
pytest tests/test_task_classifier.py -v

# 使用测试脚本
python run_tests.py --file test_task_classifier.py
```

### 4. 生成覆盖率报告

```bash
# 使用测试脚本（推荐）
python run_tests.py --coverage

# 使用pytest直接运行
pytest tests/ --cov=src --cov-report=html --cov-report=term
```

覆盖率报告会生成到 `htmlcov/` 目录，打开 `htmlcov/index.html` 查看详细报告。

## 📊 测试覆盖范围

### TaskClassifier测试 (`test_task_classifier.py`)
- ✅ 初始化和默认权重
- ✅ 5维度评分逻辑（数据完整性、推理复杂度、历史相似度、时间敏感性、置信度要求）
- ✅ 路径推荐（本地/桥接）
- ✅ 决策日志记录
- ✅ 权重自适应优化
- ✅ 统计信息获取
- ✅ 边界情况处理

### LocalLLMProcessor测试 (`test_llm_processor.py`)
- ✅ Ollama客户端初始化
- ✅ 服务连接检测
- ✅ 模型验证
- ✅ 文本生成（generate和chat）
- ✅ 超时处理
- ✅ 战役阶段描述生成
- ✅ 相似案例对比分析
- ✅ 投资建议生成
- ✅ 备用响应机制
- ✅ 提示词模板管理

### VisualizationModule测试 (`test_visualization.py`)
- ✅ K线图生成（带战役标注）
- ✅ 战役时间线图
- ✅ 特征雷达图（对比分析）
- ✅ 资金流向瀑布图
- ✅ 图表导出（PNG/HTML）
- ✅ 批量导出
- ✅ 综合仪表板
- ✅ 交互功能
- ✅ 边界情况和性能测试

### WatchlistManager测试 (`test_watchlist.py`)
- ✅ 添加/删除/更新股票
- ✅ 查询和搜索功能
- ✅ 按板块和优先级过滤
- ✅ 统计信息（总数、分布）
- ✅ 批量操作
- ✅ 数据持久化
- ✅ 边界情况处理

### BatchAnalyzer测试 (`test_batch_analyzer.py`)
- ✅ 批量分析（全部/指定股票）
- ✅ 进度跟踪和回调
- ✅ 并行处理
- ✅ 汇总报告生成
- ✅ 高优先级信号识别
- ✅ 报告导出（Markdown/CSV/JSON）
- ✅ 错误处理
- ✅ 性能测试

### BackupManager测试 (`test_backup.py`)
- ✅ 数据库备份（ZIP格式）
- ✅ 备份恢复
- ✅ 备份列表管理
- ✅ 旧备份清理
- ✅ 数据库清理
- ✅ 统计信息
- ✅ 自动备份
- ✅ 备份验证
- ✅ 压缩和性能

### CacheManager测试 (`test_cache.py`)
- ✅ LRU缓存策略
- ✅ 内存管理和限制
- ✅ 缓存统计（命中率、驱逐次数）
- ✅ 缓存过期（TTL）
- ✅ 持久化（保存/加载）
- ✅ 并发安全
- ✅ 性能测试
- ✅ 边界情况

## 🎯 测试目标

### 当前覆盖率
- **核心模块**: ~80%
- **新增模块**: ~90%
- **总体目标**: >80%

### 测试类型
1. **单元测试**: 测试单个函数/方法
2. **集成测试**: 测试模块间交互
3. **性能测试**: 验证性能指标
4. **边界测试**: 测试极端情况

## 🔧 测试最佳实践

### 1. 使用Fixtures
```python
@pytest.fixture
def config():
    """配置fixture"""
    return ConfigManager()

@pytest.fixture
def cache_manager(config):
    """CacheManager fixture"""
    return CacheManager(config)
```

### 2. 使用Mock
```python
from unittest.mock import Mock, patch

@patch('requests.get')
def test_api_call(mock_get):
    mock_get.return_value.status_code = 200
    # 测试代码
```

### 3. 参数化测试
```python
@pytest.mark.parametrize("input,expected", [
    (1, 2),
    (2, 4),
    (3, 6)
])
def test_double(input, expected):
    assert double(input) == expected
```

### 4. 临时目录
```python
def test_file_operations(tmp_path):
    file_path = tmp_path / "test.txt"
    file_path.write_text("test")
    assert file_path.exists()
```

## 📝 编写新测试

### 测试文件命名
- 文件名: `test_<module_name>.py`
- 类名: `Test<ClassName>`
- 方法名: `test_<what_it_tests>`

### 测试结构
```python
"""
测试<模块名>
测试<功能描述>
"""

import pytest
import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.module import ClassName


@pytest.fixture
def instance():
    """Fixture描述"""
    return ClassName()


class TestClassName:
    """测试类描述"""
    
    def test_method_name(self, instance):
        """测试方法描述"""
        result = instance.method()
        assert result is not None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
```

## 🐛 调试测试

### 1. 运行单个测试
```bash
pytest tests/test_cache.py::TestCacheOperations::test_set_and_get -v
```

### 2. 显示打印输出
```bash
pytest tests/test_cache.py -v -s
```

### 3. 进入调试器
```bash
pytest tests/test_cache.py --pdb
```

### 4. 只运行失败的测试
```bash
pytest --lf
```

## 📈 持续集成

### GitHub Actions示例
```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.11
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov
      - name: Run tests
        run: pytest tests/ --cov=src --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v2
```

## 🎓 学习资源

- [Pytest官方文档](https://docs.pytest.org/)
- [Python Mock对象](https://docs.python.org/3/library/unittest.mock.html)
- [测试驱动开发(TDD)](https://en.wikipedia.org/wiki/Test-driven_development)

## 💡 常见问题

### Q: 测试运行很慢怎么办？
A: 使用 `-n auto` 参数并行运行测试（需要安装pytest-xdist）:
```bash
pip install pytest-xdist
pytest tests/ -n auto
```

### Q: 如何跳过某些测试？
A: 使用 `@pytest.mark.skip` 装饰器:
```python
@pytest.mark.skip(reason="暂时跳过")
def test_something():
    pass
```

### Q: 如何标记慢速测试？
A: 使用自定义标记:
```python
@pytest.mark.slow
def test_slow_operation():
    pass

# 运行时排除慢速测试
pytest tests/ -m "not slow"
```

### Q: 测试失败如何查看详细信息？
A: 使用 `-vv` 参数:
```bash
pytest tests/ -vv
```

## 📞 获取帮助

如果遇到测试相关问题：
1. 查看测试文件中的文档字符串
2. 运行 `pytest --help` 查看所有选项
3. 查看 `TESTING.md` 了解更多测试信息

---

**最后更新**: 2024-12
**版本**: v0.8.0
