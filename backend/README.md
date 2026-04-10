# SBTI 人格测试后端 API

基于 FastAPI 的 SBTI 人格测试后端服务。

## 功能特性
- 31道题目的人格测试
- 15个维度的评分系统
- 27种常规人格 + 1种隐藏人格
- 基于曼哈顿距离的人格匹配算法

## 安装和运行

### 创建虚拟环境
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或者
venv\Scripts\activate  # Windows
```

### 安装依赖
```bash
pip install -r requirements.txt
```

### 运行服务
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## API 端点
- `GET /api/questions` - 获取所有题目
- `POST /api/submit` - 提交答案并获取结果
- `GET /api/personalities` - 获取所有人格类型
- `GET /api/personalities/{code}` - 获取特定人格详情