#!/bin/bash
# Docker部署测试脚本

echo "=========================================="
echo "Docker部署测试"
echo "=========================================="
echo ""

# 检查Docker是否安装
echo "1. 检查Docker安装..."
if ! command -v docker &> /dev/null; then
    echo "❌ Docker未安装，请先安装Docker"
    exit 1
fi
echo "✅ Docker已安装: $(docker --version)"
echo ""

# 检查docker-compose是否安装
echo "2. 检查docker-compose安装..."
if ! command -v docker-compose &> /dev/null; then
    echo "❌ docker-compose未安装，请先安装docker-compose"
    exit 1
fi
echo "✅ docker-compose已安装: $(docker-compose --version)"
echo ""

# 构建镜像
echo "3. 构建Docker镜像..."
docker-compose build
if [ $? -ne 0 ]; then
    echo "❌ 镜像构建失败"
    exit 1
fi
echo "✅ 镜像构建成功"
echo ""

# 启动容器
echo "4. 启动容器..."
docker-compose up -d
if [ $? -ne 0 ]; then
    echo "❌ 容器启动失败"
    exit 1
fi
echo "✅ 容器启动成功"
echo ""

# 等待服务启动
echo "5. 等待服务启动（30秒）..."
sleep 30
echo ""

# 检查容器状态
echo "6. 检查容器状态..."
docker-compose ps
echo ""

# 检查健康状态
echo "7. 检查健康状态..."
HEALTH=$(docker inspect --format='{{.State.Health.Status}}' stock-campaign-ai 2>/dev/null)
if [ "$HEALTH" == "healthy" ]; then
    echo "✅ 容器健康状态: $HEALTH"
elif [ "$HEALTH" == "starting" ]; then
    echo "⚠️  容器正在启动: $HEALTH"
else
    echo "❌ 容器健康状态异常: $HEALTH"
fi
echo ""

# 测试HTTP访问
echo "8. 测试HTTP访问..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:7860 2>/dev/null)
if [ "$HTTP_CODE" == "200" ]; then
    echo "✅ HTTP访问成功: $HTTP_CODE"
else
    echo "⚠️  HTTP访问状态: $HTTP_CODE（可能还在启动中）"
fi
echo ""

# 查看日志
echo "9. 查看最近日志..."
docker-compose logs --tail=20
echo ""

echo "=========================================="
echo "测试完成！"
echo "=========================================="
echo ""
echo "访问应用: http://localhost:7860"
echo ""
echo "常用命令:"
echo "  查看日志: docker-compose logs -f"
echo "  停止容器: docker-compose down"
echo "  重启容器: docker-compose restart"
echo ""
