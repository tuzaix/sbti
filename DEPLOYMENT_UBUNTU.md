# SBTI 人格测试 - Ubuntu 部署教程

本教程将指导你在 Ubuntu 服务器上部署 SBTI 人格测试应用。

## 系统要求

- Ubuntu 20.04 LTS 或更高版本
- Python 3.8+
- Node.js 16+
- 至少 1GB RAM
- 10GB 可用磁盘空间

## 部署步骤

### 1. 系统更新和基础环境准备

```bash
# 更新系统包
sudo apt update && sudo apt upgrade -y

# 安装基础工具
sudo apt install -y curl wget git nginx python3-pip python3-venv

# 安装 Node.js 16.x
curl -fsSL https://deb.nodesource.com/setup_16.x | sudo -E bash -
sudo apt install -y nodejs

# 验证安装
python3 --version  # 应该显示 3.8+
node --version     # 应该显示 16+
npm --version
```

### 2. 创建应用用户（安全考虑）

```bash
# 创建专门的应用用户
sudo useradd -m -s /bin/bash sbti-app
sudo usermod -aG www-data sbti-app

# 切换到应用用户
sudo su - sbti-app
```

### 3. 部署后端服务

```bash
# 进入应用目录
cd /home/sbti-app

# 克隆或上传你的代码
# git clone <你的仓库地址> sbti-app
# 或者直接上传代码文件

# 创建后端目录
mkdir -p sbti-app/backend
cd sbti-app/backend

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install --upgrade pip
pip install fastapi==0.104.1 uvicorn==0.24.0 pydantic==2.5.0 python-multipart==0.0.6 aiofiles==23.2.1 numpy==1.24.3

# 创建后端文件（将之前的代码文件复制到这里）
# 确保有以下文件：
# - main.py
# - config.py
# - algorithms.py

# 创建 systemd 服务文件
sudo tee /etc/systemd/system/sbti-backend.service > /dev/null <<EOF
[Unit]
Description=SBTI Backend Service
After=network.target

[Service]
Type=simple
User=sbti-app
Group=www-data
WorkingDirectory=/home/sbti-app/sbti-app/backend
Environment="PATH=/home/sbti-app/sbti-app/backend/venv/bin"
ExecStart=/home/sbti-app/sbti-app/backend/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# 重新加载 systemd 并启动服务
sudo systemctl daemon-reload
sudo systemctl enable sbti-backend
sudo systemctl start sbti-backend

# 检查服务状态
sudo systemctl status sbti-backend
```

### 4. 部署前端应用

```bash
# 回到应用目录
cd /home/sbti-app/sbti-app

# 创建前端目录
mkdir -p frontend
cd frontend

# 创建 package.json
npm init -y

# 安装依赖
npm install vue@^3.3.8 axios@^1.6.0 @vitejs/plugin-vue@^4.5.0 vite@^5.0.0

# 创建前端文件结构
mkdir -p src public/images/personalities

# 将之前的前端代码文件复制到对应位置
# - index.html -> public/index.html
# - src/main.js
# - src/App.vue
# - vite.config.js

# 构建前端
npm run build

# 构建后的文件会在 dist 目录
```

### 5. 配置 Nginx

```bash
# 创建 Nginx 配置
sudo tee /etc/nginx/sites-available/sbti-app > /dev/null <<EOF
server {
    listen 80;
    server_name your-domain.com;  # 替换为你的域名

    # 前端静态文件
    location / {
        root /home/sbti-app/sbti-app/frontend/dist;
        try_files \$uri \$uri/ /index.html;
        add_header Cache-Control "public, max-age=3600";
    }

    # 后端 API 代理
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_cache_bypass \$http_upgrade;
        
        # CORS 头
        add_header 'Access-Control-Allow-Origin' '*' always;
        add_header 'Access-Control-Allow-Methods' 'GET, POST, OPTIONS' always;
        add_header 'Access-Control-Allow-Headers' 'DNT,User-Agent,X-Requested-With,If-Modified-Since,Cache-Control,Content-Type,Range' always;
        
        # 处理预检请求
        if (\$request_method = 'OPTIONS') {
            return 204;
        }
    }

    # 人格图片
    location /images/ {
        root /home/sbti-app/sbti-app/frontend/public;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
EOF

# 启用站点
sudo ln -s /etc/nginx/sites-available/sbti-app /etc/nginx/sites-enabled/

# 测试 Nginx 配置
sudo nginx -t

# 重启 Nginx
sudo systemctl restart nginx
```

### 6. 配置防火墙

```bash
# 如果使用 UFW
sudo ufw allow 'Nginx Full'
sudo ufw enable

# 如果使用 iptables
sudo iptables -A INPUT -p tcp --dport 80 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 443 -j ACCEPT
```

### 7. 配置 HTTPS（可选但推荐）

```bash
# 安装 Certbot
sudo apt install certbot python3-certbot-nginx -y

# 获取 SSL 证书（替换为你的邮箱和域名）
sudo certbot --nginx --email your-email@example.com -d your-domain.com

# 自动续期
sudo systemctl enable certbot.timer
```

### 8. 设置自动部署脚本

创建部署脚本 `/home/sbti-app/deploy.sh`：

```bash
#!/bin/bash
set -e

echo "开始部署 SBTI 应用..."

# 更新后端代码
cd /home/sbti-app/sbti-app/backend
sudo systemctl stop sbti-backend
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl start sbti-backend

# 更新前端代码
cd /home/sbti-app/sbti-app/frontend
npm install
npm run build

# 重启 Nginx
sudo systemctl reload nginx

echo "部署完成！"
```

```bash
# 使脚本可执行
chmod +x /home/sbti-app/deploy.sh
```

### 9. 监控和日志

```bash
# 查看后端服务日志
sudo journalctl -u sbti-backend -f

# 查看 Nginx 日志
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# 查看系统日志
sudo tail -f /var/log/syslog
```

### 10. 性能优化

```bash
# 安装 PM2 作为进程管理器（可选）
sudo npm install -g pm2

# 使用 PM2 启动后端（替代 systemd）
cd /home/sbti-app/sbti-app/backend
pm2 start venv/bin/uvicorn --name sbti-backend -- main:app --host 0.0.0.0 --port 8000
pm2 save
pm2 startup
```

## 常见问题排查

### 1. 后端服务无法启动
```bash
# 检查服务状态
sudo systemctl status sbti-backend

# 查看详细日志
sudo journalctl -u sbti-backend --no-pager -l

# 手动测试后端
source /home/sbti-app/sbti-app/backend/venv/bin/activate
cd /home/sbti-app/sbti-app/backend
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 2. 前端无法访问
```bash
# 检查 Nginx 配置
sudo nginx -t

# 检查文件权限
ls -la /home/sbti-app/sbti-app/frontend/dist/

# 检查 Nginx 日志
sudo tail -f /var/log/nginx/error.log
```

### 3. 端口被占用
```bash
# 查看端口占用
sudo netstat -tulpn | grep :8000
sudo netstat -tulpn | grep :80

# 杀死占用进程
sudo kill -9 <PID>
```

## 安全建议

1. **使用非 root 用户运行应用**
2. **配置防火墙规则**
3. **定期更新系统和依赖包**
4. **使用强密码和 SSH 密钥**
5. **配置 Fail2ban 防止暴力破解**
6. **定期备份数据**

## 更新和维护

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 更新后端依赖
cd /home/sbti-app/sbti-app/backend
source venv/bin/activate
pip install --upgrade fastapi uvicorn

# 更新前端依赖
cd /home/sbti-app/sbti-app/frontend
npm update

# 重启服务
sudo systemctl restart sbti-backend
sudo systemctl reload nginx
```

---

部署完成后，你的 SBTI 人格测试应用应该可以通过域名访问了！