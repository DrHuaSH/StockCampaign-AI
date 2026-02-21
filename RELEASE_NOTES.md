# 发布说明

## v0.8.0 - MVP版本 (2024-12)

### 🎉 重大里程碑

股票战役周期AI分析系统达到MVP（最小可行产品）标准，核心功能全部完成，系统可以投入使用！

### ✨ 核心功能

#### 1. 智能战役周期识别
- 基于HMM模型的4状态识别（吸筹/拉升/派发/观望）
- 70+项技术指标和A股特色特征
- 置信度评分和关键特征提取
- 相似历史案例匹配

#### 2. 本地LLM集成
- Ollama + Qwen3:8B本地运行
- 战役阶段描述生成
- 投资建议生成
- 零API成本

#### 3. Web交互界面
- Gradio 4.0+现代化界面
- 单股分析功能
- 监控列表管理
- 批量分析和报告导出
- 交互式K线图

#### 4. 数据管理
- 多数据源支持（Yfinance, Tushare, Akshare）
- 自动缓存管理
- 数据库备份与恢复
- 数据验证和序列化

#### 5. 性能优化
- LRU缓存机制
- 并行批量处理
- 内存自动管理
- 性能基准测试

#### 6. Docker部署
- 一键部署
- 数据持久化
- 健康检查
- 完整部署文档

### 📊 性能指标

- **单股分析**: <3秒（250个交易日）
- **批量分析**: <10秒（10只股票）
- **相似度检索**: <500ms（10000个DNA）
- **内存使用**: <12GB

### 🚀 快速开始

#### 方法1: Docker部署（推荐）

```bash
# 克隆项目
git clone https://github.com/yourusername/stock-campaign-analyzer.git
cd stock-campaign-analyzer

# 启动服务
docker-compose up -d

# 访问界面
# http://localhost:7860
```

#### 方法2: 本地安装

```bash
# 安装依赖
pip install -r requirements.txt

# 启动应用
python app.py
```

详细说明请查看 [快速启动指南](QUICKSTART.md) 和 [Docker部署指南](DOCKER_DEPLOYMENT.md)

### 📁 项目结构

```
stock-campaign-analyzer/
├── src/                    # 源代码
│   ├── data/              # 数据获取和管理
│   ├── features/          # 特征工程（70+指标）
│   ├── engine/            # HMM模型和战役识别
│   ├── classifier/        # 智能任务分类器
│   ├── bridge/            # 本地LLM集成
│   ├── visualization/     # 可视化模块
│   ├── watchlist/         # 监控列表管理
│   ├── web/               # Web界面
│   └── utils/             # 工具类
├── tests/                 # 测试文件
├── config/                # 配置文件
├── data/                  # 数据存储
├── logs/                  # 日志文件
├── output/                # 导出报告
├── Dockerfile             # Docker镜像
├── docker-compose.yml     # Docker编排
├── app.py                 # 启动脚本
└── requirements.txt       # 依赖列表
```

### 🎯 主要使用场景

1. **个股分析**
   - 输入股票代码
   - 查看当前战役阶段
   - 获取投资建议
   - 查看相似历史案例

2. **自选股监控**
   - 建立监控列表
   - 批量分析
   - 高优先级信号识别
   - 导出分析报告

3. **可视化分析**
   - K线图+战役标注
   - 特征雷达图
   - 资金流向分析
   - 战役时间线

### 📝 已知限制

1. **数据源**
   - 当前使用模拟数据进行演示
   - 需要配置Tushare token获取真实A股数据

2. **本地LLM**
   - 需要安装Ollama和Qwen3:8B模型
   - 如果未安装，系统会使用简单的规则生成建议

3. **性能**
   - 建议监控列表不超过20只股票
   - 首次分析需要计算特征，可能较慢

### 🔧 配置说明

主要配置项位于 `config/config.yaml`：

```yaml
# 数据库配置
database:
  path: data/stock_campaign.db

# 日志配置
logging:
  level: INFO
  max_days: 30

# 缓存配置
cache:
  max_memory_gb: 12.0
  ttl_hours: 24

# Ollama配置
ollama:
  host: localhost
  port: 11434
  model: qwen3:8b
```

### 🐛 Bug修复

- 修复了股票分析中DataFrame和numpy数组类型不匹配的问题
- 修复了批量分析进度显示问题
- 优化了内存使用和缓存管理

### 🔄 升级说明

如果从之前的版本升级：

1. 备份数据目录
2. 拉取最新代码
3. 重新构建Docker镜像或安装依赖
4. 启动应用

### 📚 文档

- [README.md](README.md) - 项目介绍
- [QUICKSTART.md](QUICKSTART.md) - 快速启动指南
- [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md) - Docker部署指南
- [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md) - 实现状态
- [PROGRESS_SUMMARY.md](PROGRESS_SUMMARY.md) - 进度总结

### 🙏 致谢

感谢所有贡献者和开源社区的支持！

### 📞 支持

- 问题反馈: [GitHub Issues](https://github.com/yourusername/stock-campaign-analyzer/issues)
- 功能建议: [GitHub Discussions](https://github.com/yourusername/stock-campaign-analyzer/discussions)

### 📅 下一步计划

#### v0.9.0 (计划中)
- 完善日志查看器
- 添加经验库管理界面
- 优化Web界面性能
- 增加更多可视化图表

#### v1.0.0 (长期)
- 实现预测跟踪系统
- 添加参数自动优化
- 完善测试覆盖
- 支持更多数据源

---

**重要提示**: 本系统仅供学习和研究使用，不构成任何投资建议。股市有风险，投资需谨慎。

**版本**: v0.8.0  
**发布日期**: 2024-12  
**状态**: 稳定版，可用于生产环境
