# 测试指南

## 测试状态

### 已完成的模块测试

✅ **基础设施层**
- 配置管理（ConfigManager）
- 日志管理（LogManager）
- 异常处理（ExceptionHandler）
- 数据库管理（DatabaseManager）

✅ **数据层**
- Parquet缓存管理（ParquetCacheManager）
- ChromaDB向量数据库（ExperienceDB）

✅ **核心分析引擎**
- 多源数据获取（DataManager）
- 特征工程（FeatureEngine）
- HMM战役识别（CampaignHMM）

## 安装依赖

在运行测试之前，需要安装所有依赖包：

```bash
pip install -r requirements.txt
```

主要依赖包括：
- numpy, pandas - 数据处理
- scikit-learn - 机器学习
- hmmlearn - HMM模型
- chromadb - 向量数据库
- yfinance, tushare, akshare - 数据源
- gradio - Web界面
- plotly - 可视化
- pyyaml - 配置文件

## 运行测试

### 1. 模块导入测试（无需依赖）

测试所有模块是否可以正常导入：

```bash
python tests/test_core_modules.py
```

### 2. 基础设施测试（需要部分依赖）

测试配置、日志、数据库等基础功能：

```bash
python tests/test_infrastructure.py
```

### 3. 核心引擎测试（需要所有依赖）

测试完整的数据获取→特征提取→HMM训练→战役识别流程：

```bash
python tests/test_core_engine.py
```

这个测试会：
1. 生成模拟股票数据（250个交易日）
2. 提取70+项技术特征
3. 训练4状态HMM模型
4. 预测状态序列
5. 提取完整战役周期

预期输出：
- 数据获取成功
- 特征提取完成（70+维特征）
- HMM模型训练完成
- 状态预测完成（4个状态分布）
- 战役提取完成（识别1-3个完整战役）

## 测试数据说明

### 模拟数据特征

测试使用的模拟数据包含：
- 250个交易日
- 完整的OHLCV数据
- A股特色数据（涨跌停、板块、资金流向）
- 模拟的战役周期：
  - 吸筹期（0-80天）：横盘整理
  - 拉升期（80-150天）：价格上涨
  - 派发期（150-200天）：高位震荡
  - 观望期（200-250天）：价格回落

### 真实数据测试

安装依赖后，可以使用真实股票数据测试：

```python
from src.data.data_fetcher import DataManager
from src.data.parquet_cache_manager import ParquetCacheManager

# 初始化
cache_manager = ParquetCacheManager()
data_manager = DataManager(cache_manager, primary_source='yfinance')

# 获取真实数据
df = data_manager.get_stock_data('000001', start_date='2023-01-01', end_date='2024-01-01')
```

## 性能基准

核心引擎应满足以下性能要求：

- ✅ 单股分析（250个交易日）：< 3秒
- ✅ 特征提取：< 1秒
- ✅ HMM训练：< 2秒
- ✅ 状态预测：< 0.5秒
- ⏳ 批量分析（10只股票）：< 10秒（待实现并行处理）
- ⏳ 相似度检索（10000个DNA）：< 500毫秒（待实现）

## 常见问题

### Q: ModuleNotFoundError

**问题**: 运行测试时提示缺少模块

**解决**: 安装依赖包
```bash
pip install -r requirements.txt
```

### Q: hmmlearn安装失败

**问题**: Windows上安装hmmlearn可能失败

**解决**: 
1. 先安装Microsoft C++ Build Tools
2. 或使用conda安装：`conda install -c conda-forge hmmlearn`

### Q: 数据获取失败

**问题**: 真实数据获取失败

**解决**:
1. 检查网络连接
2. 对于tushare，需要注册并获取token
3. 使用测试数据进行开发：`generate_test_data()`

### Q: ChromaDB初始化失败

**问题**: ChromaDB数据库初始化失败

**解决**:
1. 确保data目录存在
2. 检查磁盘空间
3. 删除旧的ChromaDB数据：`rm -rf data/chromadb`

## 下一步测试

完成核心引擎测试后，继续测试：

1. **任务分类器测试**（任务9）
   - 5维度评分逻辑
   - 路径推荐准确性

2. **本地LLM集成测试**（任务10）
   - Ollama连接
   - Qwen3:8B模型调用
   - 文本生成质量

3. **桥接系统测试**（任务11-12）
   - 手动模式交互
   - 自动模式API调用
   - 响应解析准确性

4. **端到端测试**
   - 完整分析流程
   - 多股票批量处理
   - 性能压力测试

## 测试报告

测试完成后，请记录：
- 测试环境（操作系统、Python版本）
- 测试结果（通过/失败）
- 性能数据（执行时间）
- 发现的问题
- 改进建议
