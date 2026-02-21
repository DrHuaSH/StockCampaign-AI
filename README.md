# 股票战役周期AI分析系统

基于 HMM（隐马尔可夫模型）和本地 LLM 的智能股票战役周期分析系统。

## 🌟 功能特点

- **智能阶段识别**: 使用 HMM 模型识别股票的吸筹、拉升、派发、观望四个阶段
- **多数据源支持**: 支持 Tushare、AKShare、Yahoo Finance 多个数据源
- **历史案例匹配**: 基于向量数据库的相似历史案例搜索
- **本地 LLM 分析**: 使用 Ollama 进行本地化智能分析
- **Web 可视化界面**: 基于 Gradio 的交互式 Web 界面
- **批量分析**: 支持监控列表批量分析
- **预测跟踪**: 记录和跟踪预测结果，生成质量报告

## 📋 系统要求

- Python 3.10+
- Ollama (用于本地 LLM)
- 8GB+ RAM
- macOS / Linux / Windows

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/YOUR_USERNAME/StockCampaign-AI.git
cd StockCampaign-AI
```

### 2. 创建虚拟环境

```bash
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# 或
venv\Scripts\activate  # Windows
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置系统

复制配置文件模板：
```bash
cp config/config.yaml.example config/config.yaml
```

编辑 `config/config.yaml`，填入您的配置：
- Tushare Token: 在 [Tushare Pro](https://tushare.pro) 注册获取
- Ollama 配置: 确保 Ollama 已安装并运行

### 5. 安装 Ollama

```bash
# macOS
brew install ollama

# 启动 Ollama 服务
ollama serve

# 下载模型（新终端）
ollama pull qwen3:8b
```

### 6. 启动 Web 界面

```bash
bash start_web.sh
```

访问 http://localhost:7860

## 📁 项目结构

```
StockCampaign-AI/
├── src/
│   ├── bridge/          # 桥接系统（本地/远程LLM）
│   ├── classifier/      # 任务分类器
│   ├── data/           # 数据获取和管理
│   ├── engine/         # 核心分析引擎
│   ├── features/       # 特征工程
│   ├── tracking/       # 预测跟踪
│   ├── utils/          # 工具函数
│   ├── visualization/  # 可视化模块
│   ├── watchlist/      # 监控列表
│   └── web/            # Web 界面
├── config/             # 配置文件
├── data/              # 数据存储（不提交到 git）
├── logs/              # 日志文件（不提交到 git）
├── output/            # 输出文件
└── requirements.txt   # Python 依赖
```

## 🔧 配置说明

### 数据源配置

系统支持三种数据源，按优先级使用：

1. **Tushare Pro** (推荐)
   - 需要注册获取 token
   - 数据质量高，更新及时
   - 支持 A 股特色数据

2. **AKShare**
   - 免费开源
   - 无需注册
   - 数据较全面

3. **Yahoo Finance**
   - 国际数据源
   - 免费使用
   - 可能有访问限制

### Ollama 模型

推荐使用的模型：
- `qwen3:8b` (默认，中文支持好)
- `llama3:8b`
- `mistral:7b`

## 📊 使用示例

### 单股分析

1. 在 Web 界面输入股票代码（如：600519）
2. 点击"开始分析"
3. 查看阶段判断、相似案例和投资建议

### 批量分析

1. 在"监控列表"标签页添加股票
2. 点击"批量分析"
3. 查看汇总报告和详细结果

### 经验库搜索

1. 在"经验库搜索"标签页
2. 输入筛选条件
3. 查看历史战役案例

## 🛠️ 开发

### 运行测试

```bash
pytest tests/
```

### 代码格式化

```bash
black src/
flake8 src/
```

## 📝 更新日志

### v1.0.0 (2026-02-21)
- ✅ 核心 HMM 模型实现
- ✅ 多数据源支持
- ✅ Web 界面
- ✅ 批量分析功能
- ✅ 预测跟踪系统
- ✅ Tushare Pro 集成

## �� 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## ⚠️ 免责声明

本系统仅供学习和研究使用，不构成任何投资建议。股市有风险，投资需谨慎。

## 📧 联系方式

如有问题或建议，请提交 Issue。

---

**注意**: 请勿将包含敏感信息的配置文件（如 `config/config.yaml`）提交到公共仓库。
