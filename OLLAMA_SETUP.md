# Ollama设置指南

## 模型配置

本项目使用 **Qwen3:8b** 作为默认的本地LLM模型。

### 为什么选择Qwen3:8b？

1. **更好的工具调用能力** - Qwen3系列专门优化了工具调用和函数调用能力
2. **8B参数** - 在性能和资源占用之间取得良好平衡
3. **中文优化** - 对中文股票分析场景有更好的理解
4. **最新版本** - 相比Qwen2.5有更多改进

---

## 安装步骤

### 1. 安装Ollama

**macOS**:
```bash
# 使用Homebrew安装
brew install ollama

# 或从官网下载
# https://ollama.ai/download
```

**Linux**:
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**Windows**:
- 从官网下载安装包：https://ollama.ai/download

### 2. 启动Ollama服务

```bash
# macOS/Linux
ollama serve

# 服务会在后台运行，监听 http://localhost:11434
```

### 3. 下载Qwen3:8b模型

```bash
# 下载并运行Qwen3:8b
ollama pull qwen3:8b

# 验证模型已安装
ollama list
```

预期输出：
```
NAME            ID              SIZE    MODIFIED
qwen3:8b        abc123def456    4.7GB   2 minutes ago
```

### 4. 测试模型

```bash
# 测试模型是否正常工作
ollama run qwen3:8b "你好，请介绍一下你自己"
```

---

## 配置文件

模型配置位于 `config/config.yaml`:

```yaml
ollama:
  host: "localhost"
  port: 11434
  model: "qwen3:8b"
  timeout: 30
```

如果需要使用其他模型，可以修改 `model` 字段。

---

## 代码中的使用

### 默认配置

```python
from src.bridge.ollama_client import LocalLLMProcessor

# 使用默认配置（qwen3:8b）
processor = LocalLLMProcessor()
```

### 自定义配置

```python
# 使用其他模型
processor = LocalLLMProcessor(
    model="qwen3:14b",  # 或其他模型
    host="http://localhost:11434",
    temperature=0.3,
    max_tokens=1500
)
```

---

## 备用响应机制

如果Ollama服务不可用，系统会自动使用备用响应机制：

```python
processor = LocalLLMProcessor()

if processor.is_available:
    print("✓ Ollama服务可用，使用本地LLM")
else:
    print("⚠️ Ollama服务不可用，使用备用响应")

# 无论Ollama是否可用，以下代码都能正常工作
description = processor.generate_stage_description(...)
```

---

## 性能优化

### 1. 内存使用

Qwen3:8b大约需要：
- **最小内存**: 8GB RAM
- **推荐内存**: 16GB RAM
- **GPU加速**: 可选（NVIDIA GPU with CUDA）

### 2. 响应速度

- **首次加载**: 5-10秒（模型加载到内存）
- **后续请求**: 1-3秒/请求
- **并发处理**: 支持（但会增加内存使用）

### 3. GPU加速（可选）

如果有NVIDIA GPU：

```bash
# 检查GPU是否可用
ollama run qwen3:8b --gpu

# Ollama会自动使用GPU加速
```

---

## 常见问题

### Q1: 模型下载很慢怎么办？

A: Qwen3:8b模型大小约4.7GB，下载时间取决于网络速度。可以：
- 使用国内镜像源
- 在网络较好的时间段下载
- 使用代理加速

### Q2: 内存不足怎么办？

A: 如果8GB内存不够，可以：
- 使用更小的模型：`qwen3:4b`
- 关闭其他占用内存的程序
- 使用备用响应机制（不需要Ollama）

### Q3: 如何切换到其他模型？

A: 修改配置文件或代码中的模型名称：

```python
# 使用Qwen3:14b（需要更多内存）
processor = LocalLLMProcessor(model="qwen3:14b")

# 使用Llama3
processor = LocalLLMProcessor(model="llama3:8b")

# 使用Mistral
processor = LocalLLMProcessor(model="mistral:7b")
```

### Q4: Ollama服务启动失败？

A: 检查：
1. 端口11434是否被占用：`lsof -i :11434`
2. Ollama是否正确安装：`ollama --version`
3. 查看日志：`ollama serve` 的输出

### Q5: 如何验证Ollama正常工作？

A: 运行测试：

```bash
# 运行LLM处理器测试
./venv/bin/python -m pytest tests/test_llm_processor.py -v

# 运行演示脚本
./venv/bin/python demo_p0_features.py
```

---

## 生产环境建议

### Docker部署

如果使用Docker部署，在 `docker-compose.yml` 中添加Ollama服务：

```yaml
services:
  ollama:
    image: ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    command: serve

  app:
    build: .
    depends_on:
      - ollama
    environment:
      - OLLAMA_HOST=http://ollama:11434

volumes:
  ollama_data:
```

### 自动启动

**macOS** (使用launchd):
```bash
# 创建启动配置
cat > ~/Library/LaunchAgents/com.ollama.plist << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.ollama</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/local/bin/ollama</string>
        <string>serve</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
</dict>
</plist>
EOF

# 加载配置
launchctl load ~/Library/LaunchAgents/com.ollama.plist
```

**Linux** (使用systemd):
```bash
# 创建服务文件
sudo cat > /etc/systemd/system/ollama.service << EOF
[Unit]
Description=Ollama Service
After=network.target

[Service]
Type=simple
User=$USER
ExecStart=/usr/local/bin/ollama serve
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# 启动服务
sudo systemctl enable ollama
sudo systemctl start ollama
```

---

## 监控和日志

### 检查服务状态

```bash
# 检查Ollama是否运行
curl http://localhost:11434/api/tags

# 查看已安装的模型
ollama list

# 查看模型信息
ollama show qwen3:8b
```

### 日志位置

- **macOS**: `~/Library/Logs/Ollama/`
- **Linux**: `/var/log/ollama/` 或 `~/.ollama/logs/`
- **Windows**: `%USERPROFILE%\.ollama\logs\`

---

## 更新模型

```bash
# 更新到最新版本
ollama pull qwen3:8b

# 删除旧版本（可选）
ollama rm qwen3:8b@old_version
```

---

## 相关资源

- **Ollama官网**: https://ollama.ai
- **Qwen3文档**: https://github.com/QwenLM/Qwen
- **模型列表**: https://ollama.ai/library
- **项目文档**: 查看 `README.md` 和 `IMPLEMENTATION_PROGRESS.md`

---

**最后更新**: 2024-02-21  
**模型版本**: Qwen3:8b
