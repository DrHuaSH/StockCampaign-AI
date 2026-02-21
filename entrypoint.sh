#!/bin/bash
# 股票战役周期AI分析系统 - Docker容器初始化脚本

set -e

echo "=========================================="
echo "股票战役周期AI分析系统"
echo "Stock Campaign AI Analysis System"
echo "=========================================="
echo ""

# 创建必要的目录
echo "📁 创建必要的目录..."
mkdir -p data logs output config
echo "✅ 目录创建完成"
echo ""

# 检查配置文件
echo "⚙️  检查配置文件..."
if [ ! -f "config/config.yaml" ]; then
    echo "⚠️  配置文件不存在，将使用默认配置"
else
    echo "✅ 配置文件已找到"
fi
echo ""

# 初始化数据库
echo "🗄️  初始化数据库..."
python -c "
from src.data.database_manager import DatabaseManager
from src.utils.log_manager import LogManager

logger = LogManager().get_logger('init')
try:
    db = DatabaseManager()
    logger.info('Database initialized successfully')
    print('✅ 数据库初始化成功')
except Exception as e:
    logger.error(f'Database initialization failed: {str(e)}')
    print(f'❌ 数据库初始化失败: {str(e)}')
    exit(1)
"
echo ""

# 检查Ollama服务（可选）
echo "🤖 检查本地LLM服务..."
python -c "
from src.bridge.ollama_client import OllamaClient
from src.utils.log_manager import LogManager

logger = LogManager().get_logger('init')
try:
    client = OllamaClient()
    if client.check_service_available():
        print('✅ Ollama服务可用')
    else:
        print('⚠️  Ollama服务不可用（可选功能）')
except Exception as e:
    print('⚠️  无法连接Ollama服务（可选功能）')
"
echo ""

# 显示系统信息
echo "📊 系统信息:"
echo "  - Python版本: $(python --version)"
echo "  - 工作目录: $(pwd)"
echo "  - 数据目录: $(ls -la data 2>/dev/null | wc -l) 个文件"
echo "  - 日志目录: $(ls -la logs 2>/dev/null | wc -l) 个文件"
echo ""

echo "=========================================="
echo "🚀 启动Gradio应用..."
echo "=========================================="
echo ""

# 启动应用
exec python app.py
