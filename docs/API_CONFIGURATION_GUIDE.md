# API配置指南

本指南详细说明如何配置和使用各个云端LLM提供商的API。

## 目录

1. [概述](#概述)
2. [OpenAI配置](#openai配置)
3. [DeepSeek配置](#deepseek配置)
4. [通义千问配置](#通义千问配置)
5. [Kimi配置](#kimi配置)
6. [Azure OpenAI配置](#azure-openai配置)
7. [安全最佳实践](#安全最佳实践)
8. [故障排查](#故障排查)

---

## 概述

### 为什么需要API配置？

系统的混合桥接功能支持两种模式：
- **手动模式**: 零成本，通过复制粘贴与AI交互
- **自动模式**: 需要API密钥，可自动调用云端LLM

自动模式适合：
- 频繁使用桥接功能
- 需要批量处理
- 追求效率和自动化

### 支持的提供商

| 提供商 | 模型示例 | 特点 | 价格 |
|--------|---------|------|------|
| OpenAI | GPT-4, GPT-3.5-turbo | 最强大，英文优秀 | 较高 |
| DeepSeek | DeepSeek-Chat | 性价比高，中文好 | 低 |
| 通义千问 | Qwen-Max, Qwen-Plus | 阿里出品，中文优秀 | 中等 |
| Kimi | Moonshot-v1-8k | 长文本，中文好 | 中等 |
| Azure OpenAI | GPT-4 | 企业级，稳定 | 较高 |

---

## OpenAI配置

### 1. 获取API密钥

1. 访问 [OpenAI Platform](https://platform.openai.com/)
2. 注册/登录账号
3. 进入 API Keys 页面
4. 点击 "Create new secret key"
5. 复制并保存密钥（只显示一次）

### 2. 配置参数

在系统的API配置页面填写：

```
API提供商: OpenAI
API端点: https://api.openai.com/v1
API密钥: sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
模型名称: gpt-4 或 gpt-3.5-turbo
最大Token数: 2000
Temperature: 0.7
超时时间: 30秒
```

### 3. 推荐模型

- **gpt-4**: 最强大，适合复杂分析
- **gpt-3.5-turbo**: 快速且便宜，适合日常使用
- **gpt-4-turbo**: 平衡性能和成本

### 4. 定价参考

- GPT-4: $0.03/1K tokens (输入), $0.06/1K tokens (输出)
- GPT-3.5-turbo: $0.0015/1K tokens (输入), $0.002/1K tokens (输出)

### 5. 注意事项

- 需要国际信用卡
- 可能需要VPN访问
- 注意API配额限制
- 定期检查账单

---

## DeepSeek配置

### 1. 获取API密钥

1. 访问 [DeepSeek Platform](https://platform.deepseek.com/)
2. 注册账号（支持手机号）
3. 进入API管理页面
4. 创建新的API密钥
5. 复制密钥

### 2. 配置参数

```
API提供商: DeepSeek
API端点: https://api.deepseek.com/v1
API密钥: sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
模型名称: deepseek-chat
最大Token数: 2000
Temperature: 0.7
超时时间: 30秒
```

### 3. 推荐模型

- **deepseek-chat**: 通用对话模型，中文表现优秀
- **deepseek-coder**: 代码专用（本系统不需要）

### 4. 定价参考

- DeepSeek-Chat: ¥0.001/1K tokens (输入), ¥0.002/1K tokens (输出)
- 非常便宜，性价比极高

### 5. 优势

- 价格低廉
- 中文能力强
- 国内访问快
- 支持支付宝

---

## 通义千问配置

### 1. 获取API密钥

1. 访问 [阿里云DashScope](https://dashscope.aliyun.com/)
2. 登录阿里云账号
3. 开通DashScope服务
4. 创建API Key
5. 复制密钥

### 2. 配置参数

```
API提供商: 通义千问 (Qwen)
API端点: https://dashscope.aliyuncs.com/api/v1
API密钥: sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
模型名称: qwen-max 或 qwen-plus
最大Token数: 2000
Temperature: 0.7
超时时间: 30秒
```

### 3. 推荐模型

- **qwen-max**: 最强版本，适合复杂任务
- **qwen-plus**: 平衡版本，日常使用
- **qwen-turbo**: 快速版本，简单任务

### 4. 定价参考

- Qwen-Max: ¥0.04/1K tokens (输入), ¥0.12/1K tokens (输出)
- Qwen-Plus: ¥0.008/1K tokens (输入), ¥0.024/1K tokens (输出)
- Qwen-Turbo: ¥0.003/1K tokens (输入), ¥0.006/1K tokens (输出)

### 5. 优势

- 阿里云生态
- 中文能力强
- 国内访问稳定
- 企业级支持

---

## Kimi配置

### 1. 获取API密钥

1. 访问 [Moonshot AI Platform](https://platform.moonshot.cn/)
2. 注册账号
3. 进入API管理
4. 创建API Key
5. 复制密钥

### 2. 配置参数

```
API提供商: Kimi
API端点: https://api.moonshot.cn/v1
API密钥: sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
模型名称: moonshot-v1-8k 或 moonshot-v1-32k
最大Token数: 2000
Temperature: 0.7
超时时间: 30秒
```

### 3. 推荐模型

- **moonshot-v1-8k**: 标准版本，8K上下文
- **moonshot-v1-32k**: 长文本版本，32K上下文
- **moonshot-v1-128k**: 超长文本版本，128K上下文

### 4. 定价参考

- Moonshot-v1-8k: ¥0.012/1K tokens (输入), ¥0.012/1K tokens (输出)
- Moonshot-v1-32k: ¥0.024/1K tokens (输入), ¥0.024/1K tokens (输出)

### 5. 优势

- 长文本处理能力强
- 中文表现优秀
- 价格合理
- 响应速度快

---

## Azure OpenAI配置

### 1. 获取API密钥

1. 登录 [Azure Portal](https://portal.azure.com/)
2. 创建Azure OpenAI资源
3. 部署模型（如GPT-4）
4. 获取端点和密钥

### 2. 配置参数

```
API提供商: Azure OpenAI
API端点: https://YOUR_RESOURCE.openai.azure.com
API密钥: xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
模型名称: 您部署的模型名称
最大Token数: 2000
Temperature: 0.7
超时时间: 30秒
```

### 3. 注意事项

- 端点URL包含您的资源名称
- 模型名称是您在Azure中部署时设置的名称
- 需要Azure订阅
- 企业级SLA保障

### 4. 优势

- 企业级稳定性
- 数据隐私保护
- 合规性保证
- 技术支持

---

## 安全最佳实践

### 1. API密钥管理

✅ **应该做的**:
- 定期更换API密钥（建议每3个月）
- 使用不同的密钥用于不同环境
- 立即删除泄露的密钥
- 设置API调用限制

❌ **不应该做的**:
- 在代码中硬编码密钥
- 将密钥提交到Git仓库
- 在公共场合分享密钥
- 使用同一密钥用于多个项目

### 2. 系统安全措施

本系统已实现的安全措施：
- ✅ AES-256加密存储API密钥
- ✅ 密钥不在界面明文显示
- ✅ 数据库文件本地存储
- ✅ 支持设置调用限制

### 3. 成本控制

- 设置每日/每月调用限制
- 监控API使用统计
- 优先使用手动模式
- 选择性价比高的模型

### 4. 访问控制

- 不要在公网暴露系统
- 使用防火墙限制访问
- 定期检查日志
- 及时更新系统

---

## 故障排查

### 问题1: 连接测试失败

**可能原因**:
- API密钥错误
- 端点URL错误
- 网络连接问题
- API服务不可用

**解决方法**:
1. 检查API密钥是否正确
2. 确认端点URL格式
3. 测试网络连接
4. 查看提供商状态页面

### 问题2: API调用超时

**可能原因**:
- 网络延迟高
- 超时时间设置过短
- API服务响应慢

**解决方法**:
1. 增加超时时间（30-60秒）
2. 检查网络质量
3. 尝试其他提供商
4. 联系提供商技术支持

### 问题3: 达到调用限制

**现象**:
- 系统自动切换到手动模式
- 提示"API limit reached"

**解决方法**:
1. 等待限制重置（每日/每月）
2. 增加调用限制配置
3. 使用手动模式
4. 升级API套餐

### 问题4: 响应解析失败

**可能原因**:
- AI返回格式不符合要求
- 响应内容不完整
- 模型理解错误

**解决方法**:
1. 查看原始响应内容
2. 尝试重新调用
3. 调整Temperature参数
4. 使用手动模式人工检查

### 问题5: 成本过高

**优化建议**:
1. 使用更便宜的模型
2. 减少Max Tokens设置
3. 优先使用手动模式
4. 设置严格的调用限制
5. 选择性价比高的提供商

---

## 配置示例

### 示例1: 日常使用（推荐）

```yaml
提供商: DeepSeek
端点: https://api.deepseek.com/v1
模型: deepseek-chat
Max Tokens: 1500
Temperature: 0.7
超时: 30秒
每日限制: 100
每月限制: 2000
```

**特点**: 性价比高，适合日常使用

### 示例2: 高质量分析

```yaml
提供商: OpenAI
端点: https://api.openai.com/v1
模型: gpt-4
Max Tokens: 2000
Temperature: 0.7
超时: 60秒
每日限制: 20
每月限制: 500
```

**特点**: 质量最高，适合重要决策

### 示例3: 长文本处理

```yaml
提供商: Kimi
端点: https://api.moonshot.cn/v1
模型: moonshot-v1-32k
Max Tokens: 3000
Temperature: 0.7
超时: 45秒
每日限制: 50
每月限制: 1000
```

**特点**: 长文本能力强，适合复杂分析

---

## 常见问题

### Q1: 可以同时配置多个提供商吗？

**A**: 可以。系统支持配置多个提供商，您可以根据需要选择使用哪个。

### Q2: 如何选择合适的提供商？

**A**: 考虑以下因素：
- **预算**: DeepSeek最便宜，OpenAI最贵
- **质量**: OpenAI质量最高，其他也不错
- **速度**: 国内提供商访问更快
- **语言**: 中文任务选择国内提供商

### Q3: API密钥会过期吗？

**A**: 通常不会自动过期，但建议定期更换以提高安全性。

### Q4: 可以使用免费API吗？

**A**: 部分提供商提供免费额度，但通常有限制。建议使用付费API以获得稳定服务。

### Q5: 如何监控API使用情况？

**A**: 系统提供API使用统计功能，可以查看：
- 调用次数
- 成功率
- Token消耗
- 平均响应时间

---

## 技术支持

如需帮助：
1. 查看本配置指南
2. 查看提供商官方文档
3. 查看系统日志
4. 提交GitHub Issue

---

**文档版本**: v1.0  
**更新日期**: 2024-12  
**维护**: 项目团队
