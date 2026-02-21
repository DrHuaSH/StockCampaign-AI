#!/bin/bash

# 股票战役周期AI分析系统 - Web界面启动脚本

echo "========================================="
echo "  股票战役周期AI分析系统"
echo "  Web界面启动中..."
echo "========================================="
echo ""

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "❌ 错误: 虚拟环境不存在"
    echo "请先运行: python -m venv venv"
    exit 1
fi

# 检查数据目录
if [ ! -d "data" ]; then
    echo "📁 创建data目录..."
    mkdir -p data
fi

# 检查日志目录
if [ ! -d "logs" ]; then
    echo "📁 创建logs目录..."
    mkdir -p logs
fi

# 检查报告目录
if [ ! -d "reports" ]; then
    echo "📁 创建reports目录..."
    mkdir -p reports
fi

echo "✅ 环境检查完成"
echo ""
echo "🚀 启动Web界面..."
echo "   访问地址: http://localhost:7860"
echo "   按 Ctrl+C 停止服务"
echo ""
echo "========================================="
echo ""

# 启动Web应用
./venv/bin/python -m src.web.gradio_app
