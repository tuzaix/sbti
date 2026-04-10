#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试管理后台完整登录和跳转流程
"""

import requests
import json
import time

def test_full_admin_flow():
    """测试完整的后台管理流程"""
    API_BASE = "http://localhost:8000"
    
    print("=== 测试管理后台完整流程 ===")
    
    # 1. 测试健康检查
    print("\n1. 测试健康检查...")
    try:
        response = requests.get(f"{API_BASE}/health")
        print(f"健康检查状态码: {response.status_code}")
        if response.status_code == 200:
            print("[OK] 服务正常运行")
        else:
            print("[ERROR] 服务异常")
            return False
    except Exception as e:
        print(f"[ERROR] 健康检查失败: {e}")
        return False
    
    # 2. 测试登录
    print("\n2. 测试管理员登录...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{API_BASE}/api/admin/login", json=login_data)
        print(f"登录状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            token = result['access_token']
            admin_info = result['admin_info']
            print("[OK] 登录成功")
            print(f"管理员: {admin_info['username']}")
            print(f"角色: {admin_info['role']}")
            print(f"Token: {token[:20]}...")
        else:
            print(f"[ERROR] 登录失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"[ERROR] 登录请求失败: {e}")
        return False
    
    # 3. 测试统计数据获取
    print("\n3. 测试获取统计数据...")
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    try:
        response = requests.get(f"{API_BASE}/api/admin/stats", headers=headers)
        print(f"统计数据状态码: {response.status_code}")
        
        if response.status_code == 200:
            stats = response.json()
            print("[OK] 统计数据获取成功")
            print(f"总测试次数: {stats['total_tests']}")
            print(f"独立用户数: {stats['unique_users']}")
            print(f"人格分布数量: {len(stats['personality_distribution'])}")
        else:
            print(f"[ERROR] 统计数据获取失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"[ERROR] 统计数据请求失败: {e}")
        return False
    
    # 4. 测试测试记录获取
    print("\n4. 测试获取测试记录...")
    try:
        response = requests.get(f"{API_BASE}/api/admin/recent-tests", headers=headers)
        print(f"测试记录状态码: {response.status_code}")
        
        if response.status_code == 200:
            records = response.json()
            print("[OK] 测试记录获取成功")
            print(f"测试记录数量: {len(records['tests'])}")
            if records['tests']:
                latest = records['tests'][0]
                print(f"最新测试: {latest['personality_code']} - {latest['personality_name']}")
        else:
            print(f"[ERROR] 测试记录获取失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"[ERROR] 测试记录请求失败: {e}")
        return False
    
    # 5. 测试数据库统计
    print("\n5. 测试获取数据库统计...")
    try:
        response = requests.get(f"{API_BASE}/api/admin/database-stats", headers=headers)
        print(f"数据库统计状态码: {response.status_code}")
        
        if response.status_code == 200:
            db_stats = response.json()
            print("[OK] 数据库统计获取成功")
            print(f"数据库大小: {db_stats['db_size_mb']} MB")
            print(f"表统计: {db_stats['table_stats']}")
        else:
            print(f"[ERROR] 数据库统计获取失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"[ERROR] 数据库统计请求失败: {e}")
        return False
    
    print("\n=== 测试总结 ===")
    print("[OK] 所有测试通过！管理后台功能正常")
    print("[OK] 登录认证流程正常")
    print("[OK] 数据获取功能正常")
    print("[OK] 认证授权机制正常")
    
    return True

def test_frontend_flow():
    """模拟前端登录流程"""
    print("\n=== 模拟前端登录流程 ===")
    
    # 模拟前端登录过程
    print("1. 用户访问 http://localhost:3000/admin")
    print("2. 用户输入用户名: admin, 密码: admin123")
    print("3. 前端发送登录请求到 /api/admin/login")
    print("4. 后端验证成功后返回Token和管理员信息")
    print("5. 前端保存Token到localStorage")
    print("6. 前端使用Token获取统计数据")
    print("7. 前端显示管理后台界面")
    
    print("[OK] 前端登录流程模拟完成")

if __name__ == "__main__":
    print("开始测试管理后台完整功能...")
    
    success = test_full_admin_flow()
    
    if success:
        test_frontend_flow()
        print("\n[OK] 管理后台测试全部通过！")
    else:
        print("\n[ERROR] 管理后台测试失败，请检查配置")
    
    print("\n使用说明:")
    print("1. 访问 http://localhost:3000/admin")
    print("2. 使用用户名: admin, 密码: admin123 登录")
    print("3. 查看各种统计数据和分析图表")
    print("4. 管理测试记录和数据库")