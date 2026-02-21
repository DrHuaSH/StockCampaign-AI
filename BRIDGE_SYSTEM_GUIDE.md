# 桥接系统使用指南

## 概述

桥接系统（Bridge System）是股票战役周期AI分析系统的核心组件之一，用于连接本地分析引擎和云端大语言模型（LLM）。系统支持两种工作模式：

- **手动桥接模式**：通过复制粘贴的方式与云端AI交互
- **自动桥接模式**：通过API自动调用云端AI服务

## 核心功能

### 1. 双模式支持

#### 手动桥接模式（Manual Bridge）
适用场景：
- 没有API密钥或API额度有限
- 需要使用免费的AI服务（如Claude、ChatGPT网页版）
- 希望人工审核AI响应

工作流程：
1. 系统生成格式化的提示词（TO AI文本）
2. 用户复制提示词到AI对话框
3. 用户将AI响应复制回系统（FROM AI文本）
4. 系统自动解析响应内容

#### 自动桥接模式（Auto Bridge）
适用场景：
- 有可用的API密钥和额度
- 需要批量处理大量股票
- 追求自动化和效率

工作流程：
1. 系统自动调用配置的API
2. 自动发送提示词
3. 自动接收和解析响应
4. 失败时自动切换到手动模式

### 2. 多提供商支持

系统支持以下AI提供商：

| 提供商 | 标识 | 默认端点 | 默认模型 |
|--------|------|----------|----------|
| OpenAI | `openai` | https://api.openai.com/v1 | gpt-4 |
| Azure OpenAI | `azure` | https://YOUR_RESOURCE.openai.azure.com | gpt-4 |
| DeepSeek | `deepseek` | https://api.deepseek.com/v1 | deepseek-chat |
| 通义千问 | `qwen` | https://dashscope.aliyuncs.com/api/v1 | qwen-max |
| Kimi | `kimi` | https://api.moonshot.cn/v1 | moonshot-v1-8k |

### 3. API配置管理

#### 配置存储
- API密钥使用AES-256加密存储
- 支持多个提供商配置共存
- 配置持久化到SQLite数据库

#### 配置项
```python
APIConfig(
    provider='openai',           # 提供商标识
    api_key='sk-xxx',           # API密钥（自动加密）
    api_endpoint='https://...',  # API端点
    model_name='gpt-4',         # 模型名称
    max_tokens=2000,            # 最大token数
    temperature=0.7,            # 温度参数
    timeout=30,                 # 超时时间（秒）
    daily_limit=100,            # 每日调用限制（可选）
    monthly_limit=3000          # 每月调用限制（可选）
)
```

### 4. 智能响应解析

系统支持多种响应格式的自动解析：

#### JSON代码块
```json
{
    "stage": "accumulation",
    "confidence": 0.85,
    "reasoning": ["理由1", "理由2"]
}
```

#### Markdown表格
| 字段 | 值 |
|------|-----|
| stage | accumulation |
| confidence | 0.85 |

#### 编号列表
1. 当前阶段: accumulation
2. 置信度: 0.85
3. 关键依据: 主力资金流入

#### 无序列表
- 当前阶段: accumulation
- 置信度: 0.85
- 关键依据: 主力资金流入

### 5. API使用统计

系统自动记录API使用情况：
- 调用次数（总数、成功数）
- Token消耗统计
- 平均响应时间
- 成功率分析
- 按日期和提供商分组

### 6. 调用限制管理

支持设置API调用限制：
- 每日调用次数限制
- 每月调用次数限制
- 达到限制时自动切换到手动模式
- 实时限制检查

## 使用示例

### 初始化桥接系统

```python
from src.utils.database_manager import DatabaseManager
from src.bridge import BridgeSystem, BridgeMode

# 初始化数据库
db_manager = DatabaseManager("data/stock_campaign.db")

# 初始化桥接系统（默认手动模式）
bridge_system = BridgeSystem(
    db_manager=db_manager,
    default_mode=BridgeMode.MANUAL
)
```

### 配置API

```python
from src.bridge import APIConfig

# 创建API配置
config = APIConfig(
    provider='openai',
    api_key='sk-your-api-key',
    api_endpoint='https://api.openai.com/v1',
    model_name='gpt-4',
    daily_limit=100
)

# 保存配置
bridge_system.api_config_manager.save_config(config)
```

### 手动桥接模式

```python
# 1. 创建桥接请求
request = bridge_system.create_request(
    task_type='stage_analysis',
    stock_code='600519',
    stock_name='贵州茅台',
    context={
        'sector': '白酒',
        'current_data': '...',
        'technical_indicators': '...'
    }
)

# 2. 生成TO AI文本
result = bridge_system.manual_bridge(request)
to_ai_text = result['to_ai_text']

# 3. 用户复制to_ai_text到AI对话框，获取响应

# 4. 处理FROM AI响应
from_ai_text = "AI的响应内容..."
response = bridge_system.process_manual_response(
    request_id=request.request_id,
    from_ai_text=from_ai_text
)

# 5. 使用解析后的数据
if response.success and response.parsed_data:
    stage = response.parsed_data.get('stage')
    confidence = response.parsed_data.get('confidence')
    print(f"阶段: {stage}, 置信度: {confidence}")
```

### 自动桥接模式

```python
# 1. 切换到自动模式
bridge_system.set_mode(BridgeMode.AUTO)

# 2. 创建请求
request = bridge_system.create_request(
    task_type='stage_analysis',
    stock_code='600519',
    stock_name='贵州茅台',
    context={...}
)

# 3. 自动调用API
response = bridge_system.auto_bridge(
    request=request,
    provider='openai'  # 可选，不指定则使用第一个可用配置
)

# 4. 使用结果
if response.success:
    print(f"响应时间: {response.response_time:.2f}秒")
    print(f"解析数据: {response.parsed_data}")
else:
    print(f"错误: {response.error_message}")
```

### 查看统计信息

```python
# 获取桥接系统统计
stats = bridge_system.get_statistics()
print(f"总请求数: {stats['total_requests']}")
print(f"成功率: {stats['success_rate']:.2%}")

# 获取API使用统计
api_stats = bridge_system.get_api_usage_stats(
    provider='openai',
    days=30
)
print(f"30天调用次数: {api_stats['total_calls']}")
print(f"Token消耗: {api_stats['total_tokens']}")
```

## 提示词模板

系统内置三种任务类型的提示词模板：

### 1. 阶段分析（stage_analysis）
用于判断股票当前处于哪个战役阶段（吸筹/拉升/派发/观望）

### 2. 投资建议（investment_advice）
基于阶段分析结果生成投资建议

### 3. 案例对比（case_comparison）
对比当前股票与历史相似案例

## 安全性

### API密钥加密
- 使用AES-256加密算法
- 密钥派生自系统生成的主密钥
- 主密钥存储在数据库中
- 密钥在内存中使用，不写入日志

### 数据隔离
- 每个请求有唯一ID
- 请求和响应分表存储
- 支持按时间范围清理历史数据

## 错误处理

### 自动降级
- API调用失败时自动切换到手动模式
- 达到调用限制时自动切换到手动模式
- 超时自动重试（最多3次）

### 错误日志
- 所有错误记录到日志系统
- 包含详细的堆栈跟踪
- 用户友好的错误提示

## 性能优化

### 响应缓存
- 相同请求的响应可以缓存
- 减少重复API调用
- 节省API额度

### 并发控制
- 支持批量请求的并发处理
- 自动限流避免超过API限制
- 智能队列管理

## 最佳实践

### 1. 选择合适的模式
- 开发测试阶段：使用手动模式
- 生产环境小规模：使用手动模式
- 生产环境大规模：使用自动模式

### 2. 设置合理的限制
- 根据API套餐设置daily_limit和monthly_limit
- 预留20%的余量应对突发需求
- 定期检查使用统计

### 3. 监控API使用
- 每周查看API使用统计
- 关注成功率和响应时间
- 及时处理异常情况

### 4. 备份配置
- 定期导出API配置（不含密钥）
- 记录各提供商的配置参数
- 准备备用提供商

## 故障排查

### 问题：API调用失败
1. 检查API密钥是否正确
2. 检查网络连接
3. 检查API端点是否正确
4. 查看错误日志获取详细信息

### 问题：响应解析失败
1. 检查AI响应格式是否符合要求
2. 尝试不同的提示词模板
3. 查看解析器日志
4. 手动验证响应内容

### 问题：达到调用限制
1. 检查daily_limit和monthly_limit设置
2. 查看API使用统计
3. 考虑升级API套餐
4. 临时切换到手动模式

## 测试

运行测试脚本验证桥接系统：

```bash
python test_bridge_system.py
```

测试内容包括：
- 数据库初始化
- API配置管理
- 请求创建
- 手动桥接
- 响应解析
- 统计信息
- 模式切换

## 未来扩展

计划支持的功能：
- [ ] 更多AI提供商（Claude API、Gemini API等）
- [ ] 响应质量评分
- [ ] 自动选择最佳提供商
- [ ] 成本优化建议
- [ ] 响应缓存策略
- [ ] 批量请求优化

## 相关文档

- [系统架构文档](ARCHITECTURE.md)
- [API配置指南](API_CONFIG_GUIDE.md)
- [开发者文档](DEVELOPER_GUIDE.md)
