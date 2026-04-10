#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试认证流程，解决登录成功但后续请求401的问题
"""

import requests
import json

# API基础URL
API_BASE = "http://localhost:8000"

def test_admin_login():
    """测试管理员登录"""
    print("=== 测试管理员登录 ===")
    
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{API_BASE}/api/admin/login", json=login_data)
        print(f"登录状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("登录成功!")
            print(f"访问令牌: {result['access_token']}")
            print(f"管理员信息: {json.dumps(result['admin_info'], ensure_ascii=False, indent=2)}")
            return result['access_token']
        else:
            print(f"登录失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            return None
            
    except Exception as e:
        print(f"登录请求失败: {e}")
        return None

def test_admin_stats(token):
    """测试获取统计数据"""
    print("\n=== 测试获取统计数据 ===")
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    try:
        response = requests.get(f"{API_BASE}/api/admin/stats", headers=headers)
        print(f"统计数据状态码: {response.status_code}")
        
        if response.status_code == 200:
            stats = response.json()
            print("获取统计数据成功!")
            print(f"总测试次数: {stats['total_tests']}")
            print(f"独立用户数: {stats['unique_users']}")
            print(f"人格分布数量: {len(stats['personality_distribution'])}")
        else:
            print(f"获取统计数据失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            
    except Exception as e:
        print(f"获取统计数据请求失败: {e}")

def test_token_format():
    """测试Token格式"""
    print("\n=== 测试Token格式 ===")
    
    # 模拟登录获取token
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
                print(f"用户名: {username}")
                print(f"密码哈希: {password_hash}")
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

def test_health_check():
    """测试健康检查接口"""
    print("\n=== 测试健康检查接口 ===")
    
    try:
        response = requests.get(f"{API_BASE}/health")
        print(f"健康检查状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("健康检查成功!")
            print(f"服务状态: {result}")
        else:
            print(f"健康检查失败: {response.status_code}")
            
    except Exception as e:
        print(f"健康检查请求失败: {e}")

if __name__ == "__main__":
    print("开始测试管理后台认证流程...")
    
    # 测试健康检查
    test_health_check()
    
    # 测试Token格式
    token = test_token_format()
    
    if token:
        # 测试统计数据获取
        test_admin_stats(token)
    
    print("\n测试完成!")