# 配置文件说明

本文档详细说明系统的配置文件结构和各项参数的含义。

## 目录

1. [配置文件位置](#配置文件位置)
2. [配置文件结构](#配置文件结构)
3. [详细参数说明](#详细参数说明)
4. [配置示例](#配置示例)
5. [常见配置场景](#常见配置场景)

---

## 配置文件位置

主配置文件: `config/config.yaml`

其他配置文件:
- API配置: 存储在SQLite数据库中（加密）
- 日志配置: 代码中定义，可通过环境变量覆盖

---

## 配置文件结构

```yaml
# 数据源配置
data:
  primary_source: string      # 主数据源
  backup_sources: list        # 备用数据源
  cache_days: int            # 缓存天数
  fetch_timeout: int         # 获取超时时间

# 数据库配置
database:
  path: string               # 数据库文件路径
  backup_enabled: bool       # 是否启用自动备份
  backup_interval_days: int  # 备份间隔天数

# Ollama配置
ollama:
  host: string               # Ollama服务地址
  port: int                  # Ollama服务端口
  model: string              # 使用的模型名称
  timeout: int               # 请求超时时间
  max_retries: int           # 最大重试次数

# HMM模型配置
hmm:
  n_states: int              # 状态数量
  n_iter: int                # 训练迭代次数
  convergence_threshold: float  # 收敛阈值

# 特征工程配置
features:
  window_sizes: list         # 窗口大小列表
  indicators: list           # 启用的指标列表
  normalization: string      # 标准化方法

# 任务分类器配置
task_classifier:
  threshold: float           # 本地/桥接决策阈值
  weights: dict              # 各维度权重
  
# 相似度配置
similarity:
  top_k: int                 # 返回相似案例数量
  min_similarity: float      # 最小相似度阈值
  distance_metric: string    # 距离度量方法

# 性能配置
performance:
  max_memory_gb: int         # 最大内存使用(GB)
  cache_size: int            # 缓存大小
  parallel_workers: int      # 并行工作线程数

# Web界面配置
web:
  host: string               # 服务地址
  port: int                  # 服务端口
  share: bool                # 是否启用公网分享
  
# 日志配置
logging:
  level: string              # 日志级别
  max_file_size_mb: int      # 单个日志文件最大大小
  backup_count: int          # 保留的日志文件数量
```

---

## 详细参数说明

### 数据源配置 (data)

#### primary_source
- **类型**: string
- **默认值**: "yfinance"
- **可选值**: "yfinance", "tushare", "akshare"
- **说明**: 主要数据源，系统首先尝试从此源获取数据

#### backup_sources
- **类型**: list
- **默认值**: ["akshare", "tushare"]
- **说明**: 备用数据源列表，主数据源失败时依次尝试

#### cache_days
- **类型**: int
- **默认值**: 7
- **范围**: 1-30
- **说明**: 数据缓存有效期（天），过期后重新获取

#### fetch_timeout
- **类型**: int
- **默认值**: 30
- **范围**: 10-120
- **说明**: 数据获取超时时间（秒）

### 数据库配置 (database)

#### path
- **类型**: string
- **默认值**: "data/stock_campaign.db"
- **说明**: SQLite数据库文件路径

#### backup_enabled
- **类型**: bool
- **默认值**: true
- **说明**: 是否启用自动备份功能

#### backup_interval_days
- **类型**: int
- **默认值**: 7
- **范围**: 1-30
- **说明**: 自动备份间隔天数

### Ollama配置 (ollama)

#### host
- **类型**: string
- **默认值**: "localhost"
- **说明**: Ollama服务地址

#### port
- **类型**: int
- **默认值**: 11434
- **说明**: Ollama服务端口

#### model
- **类型**: string
- **默认值**: "qwen3:8b"
- **可选值**: "qwen3:8b", "llama2", "mistral"等
- **说明**: 使用的本地LLM模型

#### timeout
- **类型**: int
- **默认值**: 10
- **范围**: 5-60
- **说明**: LLM请求超时时间（秒）

#### max_retries
- **类型**: int
- **默认值**: 3
- **范围**: 1-5
- **说明**: 请求失败时的最大重试次数

### HMM模型配置 (hmm)

#### n_states
- **类型**: int
- **默认值**: 4
- **固定值**: 4（吸筹/拉升/派发/观望）
- **说明**: HMM模型的状态数量

#### n_iter
- **类型**: int
- **默认值**: 100
- **范围**: 50-500
- **说明**: EM算法训练迭代次数

#### convergence_threshold
- **类型**: float
- **默认值**: 0.01
- **范围**: 0.001-0.1
- **说明**: 训练收敛阈值，越小越精确但训练时间越长

### 特征工程配置 (features)

#### window_sizes
- **类型**: list
- **默认值**: [5, 10, 20, 60]
- **说明**: 移动平均等指标的窗口大小

#### indicators
- **类型**: list
- **默认值**: ["ma", "macd", "rsi", "kdj", "boll"]
- **说明**: 启用的技术指标列表

#### normalization
- **类型**: string
- **默认值**: "zscore"
- **可选值**: "zscore", "minmax", "robust"
- **说明**: 特征标准化方法

### 任务分类器配置 (task_classifier)

#### threshold
- **类型**: float
- **默认值**: 0.7
- **范围**: 0.5-0.9
- **说明**: 本地/桥接决策阈值
  - 评分 < threshold: 使用本地LLM
  - 评分 >= threshold: 建议使用桥接模式

#### weights
- **类型**: dict
- **默认值**:
  ```yaml
  data_completeness: 0.25
  reasoning_complexity: 0.20
  historical_similarity: 0.20
  time_sensitivity: 0.15
  confidence_requirement: 0.20
  ```
- **说明**: 各评分维度的权重，总和应为1.0

### 相似度配置 (similarity)

#### top_k
- **类型**: int
- **默认值**: 10
- **范围**: 1-50
- **说明**: 返回的相似案例数量

#### min_similarity
- **类型**: float
- **默认值**: 0.6
- **范围**: 0.0-1.0
- **说明**: 最小相似度阈值，低于此值的案例不返回

#### distance_metric
- **类型**: string
- **默认值**: "cosine"
- **可选值**: "cosine", "euclidean", "manhattan"
- **说明**: 向量距离度量方法

### 性能配置 (performance)

#### max_memory_gb
- **类型**: int
- **默认值**: 12
- **范围**: 4-32
- **说明**: 最大内存使用限制（GB），超过时清理缓存

#### cache_size
- **类型**: int
- **默认值**: 100
- **范围**: 10-1000
- **说明**: 内存缓存大小（条目数）

#### parallel_workers
- **类型**: int
- **默认值**: 4
- **范围**: 1-16
- **说明**: 批量分析时的并行工作线程数

### Web界面配置 (web)

#### host
- **类型**: string
- **默认值**: "0.0.0.0"
- **说明**: Web服务监听地址
  - "0.0.0.0": 允许外部访问
  - "127.0.0.1": 仅本地访问

#### port
- **类型**: int
- **默认值**: 7860
- **范围**: 1024-65535
- **说明**: Web服务端口

#### share
- **类型**: bool
- **默认值**: false
- **说明**: 是否启用Gradio公网分享功能

### 日志配置 (logging)

#### level
- **类型**: string
- **默认值**: "INFO"
- **可选值**: "DEBUG", "INFO", "WARNING", "ERROR"
- **说明**: 日志级别

#### max_file_size_mb
- **类型**: int
- **默认值**: 10
- **范围**: 1-100
- **说明**: 单个日志文件最大大小（MB）

#### backup_count
- **类型**: int
- **默认值**: 30
- **范围**: 1-90
- **说明**: 保留的日志文件数量

---

## 配置示例

### 示例1: 默认配置（推荐）

```yaml
data:
  primary_source: yfinance
  backup_sources: [akshare, tushare]
  cache_days: 7
  fetch_timeout: 30

database:
  path: data/stock_campaign.db
  backup_enabled: true
  backup_interval_days: 7

ollama:
  host: localhost
  port: 11434
  model: qwen3:8b
  timeout: 10
  max_retries: 3

hmm:
  n_states: 4
  n_iter: 100
  convergence_threshold: 0.01

features:
  window_sizes: [5, 10, 20, 60]
  indicators: [ma, macd, rsi, kdj, boll, atr, obv]
  normalization: zscore

task_classifier:
  threshold: 0.7
  weights:
    data_completeness: 0.25
    reasoning_complexity: 0.20
    historical_similarity: 0.20
    time_sensitivity: 0.15
    confidence_requirement: 0.20

similarity:
  top_k: 10
  min_similarity: 0.6
  distance_metric: cosine

performance:
  max_memory_gb: 12
  cache_size: 100
  parallel_workers: 4

web:
  host: 0.0.0.0
  port: 7860
  share: false

logging:
  level: INFO
  max_file_size_mb: 10
  backup_count: 30
```

### 示例2: 高性能配置

适用于高配置服务器，追求速度。

```yaml
data:
  cache_days: 14  # 更长的缓存时间
  fetch_timeout: 60

performance:
  max_memory_gb: 32  # 更大的内存限制
  cache_size: 500    # 更大的缓存
  parallel_workers: 8  # 更多并行线程

hmm:
  n_iter: 200  # 更多迭代次数，提高精度
  convergence_threshold: 0.001  # 更严格的收敛条件
```

### 示例3: 低资源配置

适用于低配置机器或Docker容器。

```yaml
data:
  cache_days: 3  # 更短的缓存时间，节省空间

performance:
  max_memory_gb: 4  # 更小的内存限制
  cache_size: 20    # 更小的缓存
  parallel_workers: 2  # 更少并行线程

hmm:
  n_iter: 50  # 更少迭代次数，加快训练
  convergence_threshold: 0.05  # 放宽收敛条件

similarity:
  top_k: 5  # 返回更少的相似案例
```

### 示例4: 开发调试配置

适用于开发和调试。

```yaml
logging:
  level: DEBUG  # 详细日志
  max_file_size_mb: 50
  backup_count: 10

web:
  host: 127.0.0.1  # 仅本地访问
  port: 7860
  share: false

ollama:
  timeout: 60  # 更长的超时时间
  max_retries: 5  # 更多重试次数
```

---

## 常见配置场景

### 场景1: 提高分析精度

```yaml
hmm:
  n_iter: 200
  convergence_threshold: 0.001

similarity:
  top_k: 20
  min_similarity: 0.7

task_classifier:
  threshold: 0.6  # 更容易触发桥接增强
```

### 场景2: 加快分析速度

```yaml
hmm:
  n_iter: 50
  convergence_threshold: 0.05

similarity:
  top_k: 5

performance:
  parallel_workers: 8
```

### 场景3: 节省存储空间

```yaml
data:
  cache_days: 1  # 最短缓存

database:
  backup_enabled: false  # 禁用自动备份

logging:
  max_file_size_mb: 5
  backup_count: 7
```

### 场景4: 生产环境部署

```yaml
web:
  host: 0.0.0.0
  port: 7860
  share: false

logging:
  level: WARNING  # 只记录警告和错误
  max_file_size_mb: 20
  backup_count: 60

database:
  backup_enabled: true
  backup_interval_days: 1  # 每天备份

performance:
  max_memory_gb: 16
  cache_size: 200
```

---

## 配置修改流程

1. **备份当前配置**
   ```bash
   cp config/config.yaml config/config.yaml.backup
   ```

2. **编辑配置文件**
   ```bash
   nano config/config.yaml
   # 或使用您喜欢的编辑器
   ```

3. **验证配置格式**
   ```bash
   python -c "import yaml; yaml.safe_load(open('config/config.yaml'))"
   ```

4. **重启应用**
   ```bash
   # 停止当前运行的应用
   # 重新启动
   python app.py
   ```

5. **检查日志**
   ```bash
   tail -f logs/app.log
   ```

---

## 配置验证

系统启动时会自动验证配置：

✅ **验证通过**:
- 所有必填字段存在
- 数值在有效范围内
- 文件路径可访问
- 格式正确

❌ **验证失败**:
- 缺少必填字段 → 使用默认值
- 数值超出范围 → 使用边界值
- 文件路径不存在 → 自动创建
- 格式错误 → 报错并退出

---

## 环境变量覆盖

部分配置可通过环境变量覆盖：

```bash
# Web服务配置
export WEB_HOST=0.0.0.0
export WEB_PORT=8080

# Ollama配置
export OLLAMA_HOST=localhost
export OLLAMA_PORT=11434

# 日志级别
export LOG_LEVEL=DEBUG

# 启动应用
python app.py
```

---

## 故障排查

### 问题1: 配置文件不生效

**检查**:
1. 文件路径是否正确
2. YAML格式是否正确
3. 是否重启了应用
4. 查看启动日志

### 问题2: 参数超出范围

**现象**: 日志中出现警告信息

**解决**: 系统会自动使用边界值，但建议修改为合理值

### 问题3: 性能问题

**优化**:
1. 调整 `parallel_workers`
2. 增加 `max_memory_gb`
3. 减少 `cache_days`
4. 优化 `hmm.n_iter`

---

## 最佳实践

1. **定期备份配置文件**
2. **使用版本控制管理配置**（注意排除敏感信息）
3. **不同环境使用不同配置**
4. **记录配置修改原因**
5. **测试配置变更的影响**

---

**文档版本**: v1.0  
**更新日期**: 2024-12  
**维护**: 项目团队
