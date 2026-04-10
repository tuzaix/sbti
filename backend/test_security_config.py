#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试新的安全配置系统
"""

from security_config import security_config
import hashlib

def test_security_config():
    """测试安全配置系统"""
    
    print("=== 测试管理员认证 ===")
    
    # 测试默认管理员账号
    username = "admin"
    password = "admin123"
    
    print(f"用户名: {username}")
    print(f"密码: {password}")
    print(f"密码哈希: {hashlib.sha256(password.encode()).hexdigest()}")
    
    # 验证管理员
    admin_info = security_config.verify_admin(username, password)
    
    if admin_info:
        print(f"[OK] 管理员验证成功")
        print(f"  用户名: {admin_info['username']}")
        print(f"  角色: {admin_info['role']}")
        print(f"  创建时间: {admin_info['created_at']}")
        print(f"  最后登录: {admin_info['last_login']}")
    else:
        print("[ERROR] 管理员验证失败")
    
    # 测试错误密码
    print("\n=== 测试错误密码 ===")
    wrong_password = "wrongpass"
    wrong_result = security_config.verify_admin(username, wrong_password)
    
    if not wrong_result:
        print("[OK] 错误密码验证失败（预期行为）")
    else:
        print("[ERROR] 错误密码验证成功（不应该发生）")
    
    # 测试不存在的用户
    print("\n=== 测试不存在的用户 ===")
    fake_user = "fakeadmin"
    fake_result = security_config.verify_admin(fake_user, password)
    
    if not fake_result:
        print("[OK] 不存在的用户验证失败（预期行为）")
    else:
        print("[ERROR] 不存在的用户验证成功（不应该发生）")
    
    # 测试获取管理员信息
    print("\n=== 测试获取管理员信息 ===")
    admin_info = security_config.get_admin_info(username)
    
    if admin_info:
        print("[OK] 获取管理员信息成功")
        print(f"  信息: {admin_info}")
        # 验证不包含密码哈希
        if "password_hash" not in admin_info:
            print("[OK] 管理员信息中不包含密码哈希（安全）")
        else:
            print("[ERROR] 管理员信息中包含密码哈希（不安全）")
    else:
        print("[ERROR] 获取管理员信息失败")
    
    # 测试获取管理员列表
    print("\n=== 测试获取管理员列表 ===")
    admin_list = security_config.list_admins()
    
    print(f"[OK] 管理员数量: {len(admin_list)}")
    for admin in admin_list:
        print(f"  - {admin['username']} ({admin['role']})")
    
    # 测试创建新管理员
    print("\n=== 测试创建新管理员 ===")
    new_username = "testadmin"
    new_password = "testpass123"
    
    try:
        new_admin = security_config.create_admin(new_username, new_password, "admin")
        print(f"[OK] 创建新管理员成功: {new_admin['username']}")
        
        # 验证新管理员
        verify_result = security_config.verify_admin(new_username, new_password)
        if verify_result:
            print("[OK] 新管理员验证成功")
        else:
            print("[ERROR] 新管理员验证失败")
            
    except Exception as e:
        print(f"[ERROR] 创建新管理员失败: {e}")
    
    # 测试更新密码
    print("\n=== 测试更新密码 ===")
    new_password = "newpass456"
    update_result = security_config.update_admin_password(username, new_password)
    
    if update_result:
        print("[OK] 密码更新成功")
        
        # 验证旧密码失败
        old_verify = security_config.verify_admin(username, password)
        if not old_verify:
            print("[OK] 旧密码验证失败（预期行为）")
        else:
            print("[ERROR] 旧密码验证成功（不应该发生）")
        
        # 验证新密码成功
        new_verify = security_config.verify_admin(username, new_password)
        if new_verify:
            print("[OK] 新密码验证成功")
        else:
            print("[ERROR] 新密码验证失败")
            
    else:
        print("[ERROR] 密码更新失败")
    
    # 测试重置为默认
    print("\n=== 测试重置为默认 ===")
    security_config.reset_to_default()
    reset_verify = security_config.verify_admin("admin", "admin123")
    
    if reset_verify:
        print("[OK] 重置为默认成功")
    else:
        print("[ERROR] 重置为默认失败")
    
    print("\n=== 安全配置测试完成 ===")

if __name__ == "__main__":
    test_security_config()