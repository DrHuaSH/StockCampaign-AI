@echo off
REM Docker部署测试脚本 (Windows)

echo ==========================================
echo Docker部署测试
echo ==========================================
echo.

REM 检查Docker是否安装
echo 1. 检查Docker安装...
docker --version >nul 2>&1
if errorlevel 1 (
    echo X Docker未安装，请先安装Docker Desktop
    exit /b 1
)
docker --version
echo √ Docker已安装
echo.

REM 检查docker-compose是否安装
echo 2. 检查docker-compose安装...
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo X docker-compose未安装
    exit /b 1
)
docker-compose --version
echo √ docker-compose已安装
echo.

REM 构建镜像
echo 3. 构建Docker镜像...
docker-compose build
if errorlevel 1 (
    echo X 镜像构建失败
    exit /b 1
)
echo √ 镜像构建成功
echo.

REM 启动容器
echo 4. 启动容器...
docker-compose up -d
if errorlevel 1 (
    echo X 容器启动失败
    exit /b 1
)
echo √ 容器启动成功
echo.

REM 等待服务启动
echo 5. 等待服务启动（30秒）...
timeout /t 30 /nobreak >nul
echo.

REM 检查容器状态
echo 6. 检查容器状态...
docker-compose ps
echo.

REM 查看日志
echo 7. 查看最近日志...
docker-compose logs --tail=20
echo.

echo ==========================================
echo 测试完成！
echo ==========================================
echo.
echo 访问应用: http://localhost:7860
echo.
echo 常用命令:
echo   查看日志: docker-compose logs -f
echo   停止容器: docker-compose down
echo   重启容器: docker-compose restart
echo.

pause
