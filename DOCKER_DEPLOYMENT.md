# Docker部署指南

本文档介绍如何使用Docker部署股票战役周期AI分析系统。

## 📋 前置要求

### 1. 安装Docker

#### Windows
1. 下载并安装 [Docker Desktop for Windows](https://www.docker.com/products/docker-desktop)
2. 启动Docker Desktop
3. 验证安装：
   ```bash
   docker --version
   docker-compose --version
   ```

#### macOS
1. 下载并安装 [Docker Desktop for Mac](https://www.docker.com/products/docker-desktop)
2. 启动Docker Desktop
3. 验证安装：
   ```bash
   docker --version
   docker-compose --version
   ```

#### Linux
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install docker.io docker-compose

# CentOS/RHEL
sudo yum install docker docker-compose

# 启动Docker服务
sudo systemctl start docker
sudo systemctl enable docker

# 验证安装
docker --version
docker-compose --version
```

### 2. 系统要求

- **CPU**: 2核心以上
- **内存**: 4GB以上（推荐8GB）
- **磁盘**: 10GB可用空间
- **网络**: 需要访问互联网（首次构建镜像）

## 🚀 快速开始

### 方法1: 使用docker-compose（推荐）

1. **克隆或下载项目**
   ```bash
   cd /path/to/StockCampaign-AI
   ```

2. **构建并启动容器**
   ```bash
   docker-compose up -d
   ```

3. **查看日志**
   ```bash
   docker-compose logs -f
   ```

4. **访问应用**
   打开浏览器访问: http://localhost:7860

5. **停止容器**
   ```bash
   docker-compose down
   ```

### 方法2: 使用Docker命令

1. **构建镜像**
   ```bash
   docker build -t stock-campaign-ai:latest .
   ```

2. **运行容器**
   ```bash
   docker run -d \
     --name stock-campaign-ai \
     -p 7860:7860 \
     -v $(pwd)/data:/app/data \
     -v $(pwd)/logs:/app/logs \
     -v $(pwd)/output:/app/output \
     -v $(pwd)/config:/app/config \
     stock-campaign-ai:latest
   ```

3. **查看日志**
   ```bash
   docker logs -f stock-campaign-ai
   ```

4. **停止容器**
   ```bash
   docker stop stock-campaign-ai
   docker rm stock-campaign-ai
   ```

## 📁 数据持久化

容器使用以下目录进行数据持久化：

- `./data` - 数据库和缓存文件
- `./logs` - 应用日志
- `./output` - 导出的报告
- `./config` - 配置文件

这些目录会自动挂载到容器中，数据不会因容器重启而丢失。

## ⚙️ 配置

### 环境变量

可以通过环境变量配置应用：

```yaml
# docker-compose.yml
environment:
  - PYTHONUNBUFFERED=1
  - GRADIO_SERVER_NAME=0.0.0.0
  - GRADIO_SERVER_PORT=7860
  - CONFIG_PATH=/app/config/config.yaml
```

### 配置文件

在 `config/config.yaml` 中修改应用配置：

```yaml
# 示例配置
database:
  path: data/stock_campaign.db

logging:
  level: INFO
  max_days: 30

# 更多配置...
```

## 🔧 常见问题

### 1. 端口已被占用

如果7860端口已被占用，修改docker-compose.yml：

```yaml
ports:
  - "8080:7860"  # 使用8080端口
```

然后访问 http://localhost:8080

### 2. 容器无法启动

查看详细日志：
```bash
docker-compose logs
```

检查容器状态：
```bash
docker-compose ps
```

### 3. 数据库初始化失败

删除旧数据并重新启动：
```bash
docker-compose down
rm -rf data/*
docker-compose up -d
```

### 4. 内存不足

增加Docker内存限制（Docker Desktop设置）：
- Windows/Mac: Docker Desktop → Settings → Resources → Memory
- 推荐设置: 4GB以上

### 5. 权限问题（Linux）

如果遇到权限问题：
```bash
# 修改目录权限
sudo chown -R $USER:$USER data logs output config

# 或者使用sudo运行
sudo docker-compose up -d
```

## 🔄 更新应用

### 更新代码

```bash
# 停止容器
docker-compose down

# 拉取最新代码
git pull

# 重新构建并启动
docker-compose up -d --build
```

### 更新依赖

如果requirements.txt有更新：
```bash
docker-compose build --no-cache
docker-compose up -d
```

## 🧹 清理

### 清理容器和镜像

```bash
# 停止并删除容器
docker-compose down

# 删除镜像
docker rmi stock-campaign-ai:latest

# 清理未使用的镜像和容器
docker system prune -a
```

### 保留数据清理

```bash
# 只删除容器，保留数据
docker-compose down

# 数据目录不会被删除
ls data/ logs/ output/
```

## 📊 监控

### 查看容器状态

```bash
# 查看运行状态
docker-compose ps

# 查看资源使用
docker stats stock-campaign-ai

# 查看健康检查
docker inspect stock-campaign-ai | grep -A 10 Health
```

### 查看日志

```bash
# 实时日志
docker-compose logs -f

# 最近100行日志
docker-compose logs --tail=100

# 特定时间的日志
docker-compose logs --since 2024-01-01T00:00:00
```

## 🌐 生产环境部署

### 使用反向代理（Nginx）

```nginx
# /etc/nginx/sites-available/stock-ai
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:7860;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 使用HTTPS

```bash
# 安装certbot
sudo apt-get install certbot python3-certbot-nginx

# 获取SSL证书
sudo certbot --nginx -d your-domain.com
```

### 自动重启

docker-compose.yml已配置自动重启：
```yaml
restart: unless-stopped
```

## 🐛 调试

### 进入容器

```bash
# 进入运行中的容器
docker exec -it stock-campaign-ai bash

# 查看文件
ls -la /app

# 运行Python命令
python -c "from src.utils.config_manager import ConfigManager; print(ConfigManager())"
```

### 查看Python日志

```bash
# 应用日志
docker exec stock-campaign-ai cat /app/logs/app.log

# 实时查看
docker exec stock-campaign-ai tail -f /app/logs/app.log
```

## 📚 更多资源

- [Docker官方文档](https://docs.docker.com/)
- [Docker Compose文档](https://docs.docker.com/compose/)
- [项目README](README.md)
- [快速开始指南](QUICKSTART.md)

## 💡 提示

1. **首次启动较慢**: 需要下载基础镜像和安装依赖，请耐心等待
2. **数据备份**: 定期备份 `data/` 目录
3. **日志清理**: 定期清理 `logs/` 目录中的旧日志
4. **资源监控**: 使用 `docker stats` 监控资源使用情况
5. **安全性**: 生产环境建议使用HTTPS和访问控制

## 🆘 获取帮助

如果遇到问题：

1. 查看日志: `docker-compose logs`
2. 检查容器状态: `docker-compose ps`
3. 查看健康检查: `docker inspect stock-campaign-ai`
4. 提交Issue到项目仓库

---

**祝您使用愉快！** 🎉
