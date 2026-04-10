"""
安全配置文件 - 存储管理员凭据和其他敏感信息
"""

import hashlib
import secrets
from typing import Dict, Any, Optional
from datetime import datetime

class SecurityConfig:
    """安全配置管理器"""
    
    def __init__(self):
        # 默认管理员账号配置
        self.default_admin = {
            "id": 1,
            "username": "admin",
            "password_hash": self._hash_password("admin123"),
            "role": "admin",
            "created_at": datetime.now().isoformat(),
            "last_login": None
        }
        
        # 存储当前管理员信息
        self._admin_users = {
            self.default_admin["username"]: self.default_admin.copy()
        }
        
        # JWT密钥（生产环境应该使用环境变量）
        self.jwt_secret = secrets.token_urlsafe(32)
        
        # 安全配置
        self.token_expiry_hours = 24
        self.max_login_attempts = 5
        self.lockout_duration_minutes = 30
    
    def _hash_password(self, password: str) -> str:
        """对密码进行SHA256哈希"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_admin(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """验证管理员身份（使用原始密码）"""
        if username not in self._admin_users:
            return None
        
        admin = self._admin_users[username]
        password_hash = self._hash_password(password)
        
        if admin["password_hash"] == password_hash:
            # 更新最后登录时间
            admin["last_login"] = datetime.now().isoformat()
            return {
                "id": admin["id"],
                "username": admin["username"],
                "role": admin["role"],
                "created_at": admin["created_at"],
                "last_login": admin["last_login"]
            }
        
        return None
    
    def verify_admin_by_hash(self, username: str, password_hash: str) -> Optional[Dict[str, Any]]:
        """验证管理员身份（使用密码哈希）"""
        if username not in self._admin_users:
            return None
        
        admin = self._admin_users[username]
        
        if admin["password_hash"] == password_hash:
            # 更新最后登录时间
            admin["last_login"] = datetime.now().isoformat()
            return {
                "id": admin["id"],
                "username": admin["username"],
                "role": admin["role"],
                "created_at": admin["created_at"],
                "last_login": admin["last_login"]
            }
        
        return None
    
    def create_admin(self, username: str, password: str, role: str = "admin") -> Dict[str, Any]:
        """创建新的管理员账号"""
        if username in self._admin_users:
            raise ValueError(f"管理员用户名 '{username}' 已存在")
        
        new_admin = {
            "id": len(self._admin_users) + 1,
            "username": username,
            "password_hash": self._hash_password(password),
            "role": role,
            "created_at": datetime.now().isoformat(),
            "last_login": None
        }
        
        self._admin_users[username] = new_admin
        return new_admin
    
    def update_admin_password(self, username: str, new_password: str) -> bool:
        """更新管理员密码"""
        if username not in self._admin_users:
            return False
        
        self._admin_users[username]["password_hash"] = self._hash_password(new_password)
        return True
    
    def get_admin_info(self, username: str) -> Optional[Dict[str, Any]]:
        """获取管理员信息（不包含密码哈希）"""
        if username not in self._admin_users:
            return None
        
        admin = self._admin_users[username].copy()
        # 移除密码哈希，提高安全性
        admin.pop("password_hash", None)
        return admin
    
    def list_admins(self) -> list:
        """获取所有管理员列表（不包含密码哈希）"""
        admins = []
        for username, admin in self._admin_users.items():
            admin_info = admin.copy()
            admin_info.pop("password_hash", None)
            admins.append(admin_info)
        return admins
    
    def delete_admin(self, username: str) -> bool:
        """删除管理员账号"""
        if username not in self._admin_users:
            return False
        
        # 不能删除最后一个管理员
        if len(self._admin_users) <= 1:
            raise ValueError("不能删除最后一个管理员账号")
        
        del self._admin_users[username]
        return True
    
    def reset_to_default(self):
        """重置为默认管理员账号"""
        self._admin_users = {
            self.default_admin["username"]: self.default_admin.copy()
        }

# 全局安全配置实例
security_config = SecurityConfig()