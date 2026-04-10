# SBTI 人格测试

基于 sbti.world 的复刻版本，使用 Python FastAPI + Vue.js 开发。

## 项目结构
```
sbti/
├── backend/           # Python FastAPI 后端
│   ├── main.py       # 主应用文件
│   ├── requirements.txt
│   └── README.md
├── frontend/          # Vue.js 前端
│   ├── index.html
│   ├── src/
│   │   ├── main.js
│   │   └── App.vue
│   ├── public/
│   │   └── images/
│   │       └── personalities/  # 人格图片
│   ├── package.json
│   └── vite.config.js
└── 文档/
    └── SBTI（sbti.world）完整复刻产品方案.md
```

## 功能特性
- 31道题目的人格测试
- 15个维度的评分系统
- 27种常规人格 + 1种隐藏人格
- 基于曼哈顿距离的人格匹配算法
- 移动端友好的响应式设计

## 快速开始

### 1. 启动后端服务
```bash
cd backend
# 激活虚拟环境
venv\Scripts\activate  # Windows
# 或者
source venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt

# 启动服务
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 2. 启动前端服务
```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 3. 访问应用
打开浏览器访问 http://localhost:3000

## API 接口
- `GET /api/questions` - 获取所有题目
- `POST /api/submit` - 提交答案并获取结果
- `GET /api/personalities` - 获取所有人格类型
- `GET /api/personalities/{code}` - 获取特定人格详情

## 技术栈
- **后端**: Python, FastAPI, Pydantic
- **前端**: Vue.js, Vite, Axios
- **部署**: 支持静态文件部署

## 注意事项
- 本项目仅供娱乐，非专业心理测试
- 人格图片需要自行下载并放置在 `frontend/public/images/personalities/` 目录下
- 建议在生产环境中配置适当的 CORS 设置

## 许可证
仅供学习和娱乐使用，请勿用于商业用途。