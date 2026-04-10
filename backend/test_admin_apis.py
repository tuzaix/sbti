#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试管理后台各个API端点
"""

import requests
import json

def test_admin_apis():
    """测试所有管理后台API"""
    API_BASE = "http://localhost:8000"
    
    # 1. 测试登录
    print("=== 1. 测试登录 ===")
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
            print(f"登录成功，获取Token: {token[:20]}...")
        else:
            print(f"登录失败: {response.text}")
            return
            
    except Exception as e:
        print(f"登录请求失败: {e}")
        return
    
    # 2. 测试各个API端点
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    apis = [
        ("统计数据", f"{API_BASE}/api/admin/stats"),
        ("最近测试", f"{API_BASE}/api/admin/recent-tests"),
        ("所有测试", f"{API_BASE}/api/admin/recent-tests?limit=200"),
        ("数据库统计", f"{API_BASE}/api/admin/database-stats")
    ]
    
    for name, url in apis:
        print(f"\n=== 测试{name} ===")
        try:
            response = requests.get(url, headers=headers)
            print(f"{name}状态码: {response.status_code}")
            
            if response.status_code == 200:
                print(f"{name}成功!")
                result = response.json()
                print(f"{name}数据类型: {type(result)}")
                if 'total_tests' in result:
                    print(f"总测试次数: {result['total_tests']}")
                elif 'tests' in result:
                    print(f"测试记录数量: {len(result['tests'])}")
                elif 'db_size_mb' in result:
                    print(f"数据库大小: {result['db_size_mb']} MB")
            else:
                print(f"{name}失败: {response.status_code}")
                print(f"错误信息: {response.text}")
                
        except Exception as e:
            print(f"{name}请求失败: {e}")

def test_token_format():
    """测试Token格式"""
    print("\n=== 测试Token格式 ===")
    
    API_BASE = "http://localhost:8000"
    
    # 登录获取Token
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{API_BASE}/api/admin/login", json=login_data)
        if response.status_code == 200:
            result = response.json()
            token = result['access_token']
            print(f"获取到的Token: {token}")
            
            # 检查Token格式
            parts = token.split(":")
            print(f"Token分割结果: {parts}")
            print(f"Token部分数量: {len(parts)}")
            
            if len(parts) == 2:
                username, password_hash = parts
                print(f"Token用户名: {username}")
                print(f"Token密码哈希: {password_hash}")
                return token
            else:
                print("Token格式不正确")
                return None
        else:
            print("登录失败，无法获取Token")
            return None
            
    except Exception as e:
        print(f"测试Token格式失败: {e}")
        return None

if __name__ == "__main__":
    print("开始测试管理后台API...")
    test_token_format()
    test_admin_apis()
    print("\n测试完成!")