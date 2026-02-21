# 快速启动指南

## 📦 安装依赖

```bash
pip install -r requirements.txt
```

## 🚀 启动应用

### 方法1: 直接运行
```bash
python app.py
```

### 方法2: 使用模块方式
```bash
python -m src.web.gradio_app
```

## 🌐 访问界面

启动后，在浏览器中访问:
```
http://localhost:7860
```

## 📝 使用说明

### 单股分析
1. 在"单股分析"标签页输入股票代码（例如: 000001）
2. 点击"开始分析"按钮
3. 等待3-5秒，查看分析结果：
   - **阶段判断**: 当前所处战役阶段（吸筹/拉升/派发/观望）
   - **相似案例**: 历史上相似的战役案例
   - **投资建议**: 基于分析的操作建议
   - **K线图**: 交互式K线图和阶段标注

### 系统状态
- 点击"刷新状态"按钮查看系统组件状态
- 绿色✅表示正常，黄色⚠️表示警告，红色❌表示错误

## ⚙️ 配置

### 本地LLM（可选）
如果需要使用本地LLM生成更详细的分析：

1. 安装Ollama: https://ollama.ai/download
2. 下载Qwen模型:
   ```bash
   ollama pull qwen2.5:latest
   ```
3. 启动Ollama服务（通常自动启动）

### 数据源配置（可选）
编辑 `config/config.yaml` 配置真实数据源：
- Tushare Token
- Akshare配置
- 其他数据源设置

## 🐛 常见问题

### 1. 端口被占用
如果7860端口被占用，可以修改 `app.py` 中的端口号：
```python
app.launch(server_port=8080)  # 改为其他端口
```

### 2. 依赖包安装失败
确保使用Python 3.11+版本：
```bash
python --version
```

### 3. 本地LLM不可用
系统会自动降级使用简化的建议生成，不影响核心分析功能。

### 4. 模拟数据
当前版本使用模拟数据进行演示。配置真实数据源后可获取实际股票数据。

## 📚 更多信息

- 完整文档: `README.md`
- 测试指南: `TESTING.md`
- 安装指南: `INSTALL.md`
- 项目进度: `PROGRESS_SUMMARY.md`

## 💡 提示

- 首次启动可能需要初始化数据库，请耐心等待
- 建议在16GB+内存的机器上运行
- 使用Chrome或Firefox浏览器以获得最佳体验
