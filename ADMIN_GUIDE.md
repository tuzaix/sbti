# SBTI 管理后台使用说明

## 默认管理员账号
- **用户名**: admin
- **密码**: admin123

## 管理后台功能

### 1. 数据概览
- 总测试次数统计
- 独立用户数统计
- 近30天测试数据
- 人格分布统计图表
- 最近测试记录

### 2. 测试记录
- 查看所有测试记录
- 显示会话ID、人格代码、人格名称、匹配度、测试时间
- 支持分页显示

### 3. 统计分析
- 每日测试趋势图表（最近30天）
- 可视化数据展示

### 4. 数据库管理
- 数据库大小统计
- 各表记录数统计
- 清理90天前旧数据功能

## 使用步骤

### 1. 访问管理后台
在测试首页点击"管理后台"按钮

### 2. 登录
使用默认账号密码登录：
- 用户名: admin
- 密码: admin123

### 3. 查看数据
登录后可以查看各种统计数据和分析图表

### 4. 数据清理
在"数据库"页面可以清理90天前的旧数据

## 安全建议

1. **修改默认密码**：首次登录后建议修改默认密码
2. **定期备份**：定期备份数据库文件
3. **访问控制**：限制管理后台的访问IP
4. **密码安全**：使用强密码，定期更换

## 数据库文件

数据库文件位于：`sbti_stats.db`

包含以下表：
- `test_records`: 测试记录表
- `admin_users`: 管理员用户表
- `daily_stats`: 每日统计表

## API接口

### 管理员登录
```
POST /api/admin/login
Content-Type: application/json

{
    "username": "admin",
    "password": "admin123"
}
```

### 获取统计数据
```
GET /api/admin/stats?days=30
Authorization: Bearer <token>
```

### 获取测试记录
```
GET /api/admin/recent-tests?limit=50
Authorization: Bearer <token>
```

### 清理旧数据
```
DELETE /api/admin/cleanup-old-data?days_to_keep=90
Authorization: Bearer <token>
```