from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import uuid
import hashlib
from datetime import datetime

# 导入配置和算法模块
from config import get_questions, get_questions_with_scores, get_personalities, get_test_info
from algorithms import calculate_dimensions, match_personality, validate_answers
from image_generator import generate_share_image
from json_data_manager import json_data_manager
from security_config import security_config

app = FastAPI(title="SBTI 人格测试", description="基于sbti.world的复刻版本", version="1.0.0")

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 安全配置
security = HTTPBearer()

# 数据模型
class Answer(BaseModel):
    question_id: int
    choice: str  # 'A' 或 'B'

class SubmitRequest(BaseModel):
    answers: List[Answer]

class PersonalityResult(BaseModel):
    code: str
    name: str
    description: str
    match_percentage: int
    dimensions: Dict[str, int]

# 管理后台数据模型
class AdminLoginRequest(BaseModel):
    username: str
    password: str

class AdminLoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    admin_info: Dict[str, Any]

class TestStatsResponse(BaseModel):
    total_tests: int
    recent_tests: int
    unique_users: int
    recent_unique_users: int
    personality_distribution: List[Dict[str, Any]]
    daily_trend: List[Dict[str, Any]]
    statistics_period_days: int

class RecentTestsResponse(BaseModel):
    tests: List[Dict[str, Any]]
    total_count: int

class DatabaseStatsResponse(BaseModel):
    db_size_bytes: int
    db_size_mb: float
    table_stats: Dict[str, int]
    first_record_date: str
    db_path: str

# 缓存数据
questions_data = get_questions_with_scores()
personalities_data = get_personalities()
test_info = get_test_info()

# 认证依赖函数
def get_current_admin(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict[str, Any]:
    """验证管理员身份"""
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未提供认证信息",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 简单的令牌验证（生产环境应该使用JWT）
    token_parts = credentials.credentials.split(":")
    if len(token_parts) != 2:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证格式",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    username, password_hash = token_parts
    admin_info = security_config.verify_admin_by_hash(username, password_hash)
    
    if not admin_info:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="管理员认证失败",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return admin_info

# API端点
@app.get("/api/questions")
async def get_questions_endpoint():
    """获取所有题目（不包含评分数据）"""
    try:
        return get_questions()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取题目失败: {str(e)}")

@app.post("/api/submit", response_model=PersonalityResult)
async def submit_answers(request: SubmitRequest):
    """提交答案并获取人格测试结果"""
    try:
        # 验证答案格式和完整性
        validate_answers(request.answers, test_info["totalQuestions"])
        
        # 计算维度分数
        dimensions = calculate_dimensions(request.answers, questions_data)
        
        # 匹配人格
        personality = match_personality(dimensions, request.answers, personalities_data)
        
        # 生成会话ID并记录测试结果
        session_id = str(uuid.uuid4())
        
        # 记录测试结果到JSON文件
        json_data_manager.record_test_result(
            session_id=session_id,
            personality_code=personality["code"],
            personality_name=personality["name"],
            match_percentage=personality["match_percentage"],
            dimensions=dimensions
        )
        
        return PersonalityResult(
            code=personality["code"],
            name=personality["name"],
            description=personality["description"],
            match_percentage=personality["match_percentage"],
            dimensions=dimensions
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理答案失败: {str(e)}")

@app.get("/api/personalities")
async def get_personalities_endpoint():
    """获取所有人格类型"""
    try:
        return [{"code": code, "name": p["name"], "description": p["description"]} 
                for code, p in personalities_data.items()]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取人格数据失败: {str(e)}")

@app.get("/api/personalities/{code}")
async def get_personality_endpoint(code: str):
    """获取特定人格详情"""
    try:
        if code not in personalities_data:
            raise HTTPException(status_code=404, detail="人格类型不存在")
        
        personality = personalities_data[code]
        return {
            "code": code,
            "name": personality["name"],
            "description": personality["description"],
            "dimensions": personality["dimensions"]
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取人格详情失败: {str(e)}")

@app.post("/api/generate-share-image")
async def generate_share_image_endpoint(request: SubmitRequest):
    """生成分享图片"""
    try:
        # 验证答案格式和完整性
        validate_answers(request.answers, test_info["totalQuestions"])
        
        # 计算维度分数
        dimensions = calculate_dimensions(request.answers, questions_data)
        
        # 匹配人格
        personality = match_personality(dimensions, request.answers, personalities_data)
        
        # 准备结果数据
        result_data = {
            "code": personality["code"],
            "name": personality["name"],
            "description": personality["description"],
            "match_percentage": personality["match_percentage"],
            "dimensions": dimensions
        }
        
        # 生成分享图片
        image_data = generate_share_image(result_data)
        
        return {
            "success": True,
            "image": image_data,
            "share_text": f"我的SBTI人格是{personality['code']} {personality['name']}，匹配度{personality['match_percentage']}%！"
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成分享图片失败: {str(e)}")

@app.get("/api/test-info")
async def get_test_info_endpoint():
    """获取测试基本信息"""
    try:
        return test_info
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取测试信息失败: {str(e)}")

@app.get("/")
async def root():
    """根路径，返回API信息"""
    return {
        "message": "SBTI 人格测试 API",
        "version": "1.0.0",
        "test_info": test_info,
        "endpoints": [
            "/api/questions",
            "/api/submit",
            "/api/personalities",
            "/api/personalities/{code}",
            "/api/test-info"
        ]
    }

@app.get("/health")
async def health_check():
    """健康检查接口"""
    return {"status": "healthy", "service": "sbti-personality-test"}

# 管理后台API
@app.post("/api/admin/login", response_model=AdminLoginResponse)
async def admin_login(request: AdminLoginRequest):
    """管理员登录"""
    try:
        # 使用安全配置模块验证管理员身份
        admin_info = security_config.verify_admin(request.username, request.password)
        if not admin_info:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户名或密码错误"
            )
        
        # 更新管理员登录时间
        json_data_manager.update_admin_login_time(request.username)
        
        # 生成简单的访问令牌（生产环境应该使用JWT）
        password_hash = hashlib.sha256(request.password.encode()).hexdigest()
        access_token = f"{request.username}:{password_hash}"
        
        return AdminLoginResponse(
            access_token=access_token,
            admin_info=admin_info
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"登录失败: {str(e)}")

@app.get("/api/admin/stats", response_model=TestStatsResponse)
async def get_admin_stats(
    days: int = 30,
    current_admin: Dict[str, Any] = Depends(get_current_admin)
):
    """获取测试统计数据"""
    try:
        stats = json_data_manager.get_test_statistics(days)
        return TestStatsResponse(**stats)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计数据失败: {str(e)}")

@app.get("/api/admin/recent-tests", response_model=RecentTestsResponse)
async def get_recent_tests(
    limit: int = 50,
    current_admin: Dict[str, Any] = Depends(get_current_admin)
):
    """获取最近的测试记录"""
    try:
        tests = json_data_manager.get_recent_tests(limit)
        return RecentTestsResponse(
            tests=tests,
            total_count=len(tests)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取测试记录失败: {str(e)}")

@app.get("/api/admin/database-stats", response_model=DatabaseStatsResponse)
async def get_database_stats(
    current_admin: Dict[str, Any] = Depends(get_current_admin)
):
    """获取数据库统计信息"""
    try:
        stats = json_data_manager.get_database_stats()
        return DatabaseStatsResponse(**stats)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取数据库统计失败: {str(e)}")

@app.delete("/api/admin/cleanup-old-data")
async def cleanup_old_data(
    days_to_keep: int = 90,
    current_admin: Dict[str, Any] = Depends(get_current_admin)
):
    """清理旧数据"""
    try:
        deleted_count = json_data_manager.cleanup_old_data(days_to_keep)
        return {
            "success": True,
            "deleted_count": deleted_count,
            "message": f"成功清理了 {deleted_count} 条旧数据"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"清理数据失败: {str(e)}")

# 调试接口：重置管理员密码
@app.post("/api/admin/reset-password")
async def reset_admin_password():
    """重置管理员密码为默认密码（仅用于调试）"""
    try:
        import hashlib
        admin_password_hash = hashlib.sha256('admin123'.encode()).hexdigest()
        
        # 更新管理员密码
        data = json_data_manager._load_json(json_data_manager.admin_users_file)
        for user in data.get("users", []):
            if user["username"] == "admin":
                user["password_hash"] = admin_password_hash
                break
        data["metadata"]["updated_at"] = datetime.now().isoformat()
        json_data_manager._save_json(json_data_manager.admin_users_file, data)
        
        return {
            "success": True,
            "message": "管理员密码已重置为 admin123"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"重置密码失败: {str(e)}")

@app.get("/")
async def root():
    """根路径，返回API信息"""
    return {
        "message": "SBTI 人格测试 API",
        "version": "1.0.0",
        "test_info": test_info,
        "endpoints": [
            "/api/questions",
            "/api/submit",
            "/api/personalities",
            "/api/personalities/{code}",
            "/api/test-info",
            "/api/generate-share-image",
            "/api/admin/login",
            "/api/admin/stats",
            "/api/admin/recent-tests",
            "/api/admin/database-stats",
            "/api/admin/cleanup-old-data",
            "/api/admin/reset-password"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)