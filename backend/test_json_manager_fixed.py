#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试新的JSON数据管理器
"""

from json_data_manager import json_data_manager
import hashlib

def test_json_data_manager():
    """测试JSON数据管理器"""
    
    print("=== 测试管理员登录 ===")
    
    # 计算 admin123 的 SHA256 哈希值
    password = "admin123"
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    print(f"密码: {password}")
    print(f"SHA256 哈希: {password_hash}")
    
    # 验证管理员
    admin_info = json_data_manager.verify_admin("admin", password_hash)
    
    if admin_info:
        print(f"[OK] 管理员验证成功: {admin_info['username']}")
        print(f"  角色: {admin_info['role']}")
        print(f"  创建时间: {admin_info['created_at']}")
    else:
        print("[ERROR] 管理员验证失败")
    
    print("\n=== 测试记录测试数据 ===")
    
    # 记录一些测试数据
    test_session_id = "test-session-123"
    result = json_data_manager.record_test_result(
        session_id=test_session_id,
        personality_code="INTJ",
        personality_name="建筑师",
        match_percentage=85,
        dimensions={"外向": 20, "内向": 80, "思考": 75, "情感": 25},
        user_agent="Test Browser",
        ip_address="192.168.1.100"
    )
    
    if result:
        print("[OK] 测试数据记录成功")
    else:
        print("[ERROR] 测试数据记录失败")
    
    print("\n=== 测试获取统计信息 ===")
    
    stats = json_data_manager.get_test_statistics(days=30)
    print(f"总测试次数: {stats.get('total_tests', 0)}")
    print(f"独立用户数: {stats.get('unique_users', 0)}")
    print(f"人格分布: {len(stats.get('personality_distribution', []))} 种")
    
    print("\n=== 测试获取最近记录 ===")
    
    recent_tests = json_data_manager.get_recent_tests(limit=10)
    print(f"最近测试记录数量: {len(recent_tests)}")
    
    if recent_tests:
        latest_test = recent_tests[0]
        print(f"最新测试: {latest_test['personality_code']} - {latest_test['personality_name']}")
        print(f"匹配度: {latest_test['match_percentage']}%")
    
    print("\n=== 测试数据库统计 ===")
    
    db_stats = json_data_manager.get_database_stats()
    print(f"数据库大小: {db_stats.get('db_size_mb', 0)} MB")
    print(f"表统计: {db_stats.get('table_stats', {})}")

if __name__ == "__main__":
    test_json_data_manager()