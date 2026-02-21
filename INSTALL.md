# 安装指南

## 系统要求

- Python 3.11 或更高版本
- 16GB+ RAM (推荐)
- Windows/Linux/macOS

## 安装步骤

### 1. 安装Python依赖

```bash
pip install -r requirements.txt
```

### 2. 安装Ollama（本地LLM）

访问 https://ollama.ai 下载并安装Ollama

### 3. 拉取Qwen3:8B模型

```bash
ollama pull qwen3:8b
```

### 4. 验证安装

```bash
python src/main.py
```

### 5. 运行测试（可选）

```bash
python tests/test_basic.py
```

## 配置

编辑 `config/config.yaml` 文件以自定义系统配置。

## 故障排查

### 问题: ModuleNotFoundError

解决: 确保已安装所有依赖
```bash
pip install -r requirements.txt
```

### 问题: Ollama连接失败

解决: 
1. 确保Ollama服务正在运行
2. 检查配置文件中的host和port设置

### 问题: 数据库初始化失败

解决: 确保data目录有写入权限
```bash
mkdir -p data logs
chmod 755 data logs
```

## 下一步

系统初始化完成后，可以：
1. 启动Web界面（开发中）
2. 运行单股分析
3. 管理自选股监控列表

详见 README.md 了解更多信息。
