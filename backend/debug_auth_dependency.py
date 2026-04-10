#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试认证依赖函数问题
"""

from security_config import security_config
import hashlib

def debug_auth_dependency():
    """调试认证依赖函数"""
    
    print("=== 调试认证依赖函数 ===")
    
    # 模拟从Token提取的用户名和密码哈希
    username = "admin"
    password_from_token = "240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9"
    
    print(f"Token中的用户名: {username}")
    print(f"Token中的密码哈希: {password_from_token}")
    
    # 检查安全配置中的管理员
    if username in security_config._admin_users:
        admin = security_config._admin_users[username]
        stored_hash = admin["password_hash"]
        print(f"存储的密码哈希: {stored_hash}")
        print(f"哈希匹配: {stored_hash == password_from_token}")
        
        # 验证管理员
        result = security_config.verify_admin(username, "admin123")
        print(f"验证结果: {result}")
        
        if result:
            print("✓ 认证成功")
        else:
            print("✗ 认证失败")
    else:
        print("未找到管理员用户")

def test_password_hashing():
    """测试密码哈希过程"""
    
    print("\n=== 测试密码哈希过程 ===")
    
    password = "admin123"
    hash1 = hashlib.sha256(password.encode()).hexdigest()
    hash2 = hashlib.sha256(password.encode()).hexdigest()
    
    print(f"密码: {password}")
    print(f"哈希1: {hash1}")
    print(f"哈希2: {hash2}")
    print(f"哈希一致: {hash1 == hash2}")

if __name__ == "__main__":
    debug_auth_dependency()
    test_password_hashing()