#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试安全配置验证问题
"""

from security_config import security_config
import hashlib

def debug_security_config():
    """调试安全配置"""
    
    print("=== 调试安全配置 ===")
    
    # 获取当前配置
    print(f"当前管理员用户: {list(security_config._admin_users.keys())}")
    
    # 检查默认管理员
    if 'admin' in security_config._admin_users:
        admin = security_config._admin_users['admin']
        print(f"管理员信息: {admin}")
        print(f"密码哈希: {admin['password_hash']}")
        
        # 测试密码验证
        test_password = "admin123"
        test_hash = hashlib.sha256(test_password.encode()).hexdigest()
        print(f"测试密码: {test_password}")
        print(f"测试哈希: {test_hash}")
        print(f"哈希匹配: {admin['password_hash'] == test_hash}")
        
        # 测试验证函数
        result = security_config.verify_admin('admin', 'admin123')
        print(f"验证结果: {result}")
        
        if result:
            print("✓ 验证成功")
        else:
            print("✗ 验证失败")
    else:
        print("未找到admin用户")

def test_token_generation():
    """测试Token生成逻辑"""
    
    print("\n=== 测试Token生成 ===")
    
    # 模拟登录过程
    username = "admin"
    password = "admin123"
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    print(f"用户名: {username}")
    print(f"密码: {password}")
    print(f"密码哈希: {password_hash}")
    
    # 生成Token
    token = f"{username}:{password_hash}"
    print(f"生成的Token: {token}")
    
    # 解析Token
    token_parts = token.split(":")
    print(f"Token分割: {token_parts}")
    print(f"Token部分数量: {len(token_parts)}")
    
    if len(token_parts) == 2:
        token_username, token_hash = token_parts
        print(f"Token用户名: {token_username}")
        print(f"Token哈希: {token_hash}")
        
        # 验证Token中的哈希
        admin_info = security_config.verify_admin(token_username, password)
        print(f"Token验证结果: {admin_info}")

if __name__ == "__main__":
    debug_security_config()
    test_token_generation()