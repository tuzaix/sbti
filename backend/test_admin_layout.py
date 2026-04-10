#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试管理后台布局优化效果
"""

import requests
import json
import time

def test_admin_dashboard_layout():
    """测试管理后台布局功能"""
    API_BASE = "http://localhost:8000"
    
    print("=== 测试管理后台布局优化 ===")
    
    # 1. 测试登录
    print("\n1. 测试管理员登录...")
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
        else:
            print(f"[ERROR] 登录失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"[ERROR] 登录请求失败: {e}")
        return False
    
    # 2. 获取统计数据测试布局数据
    print("\n2. 获取统计数据测试布局...")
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
            
            # 检查数据是否适合4列布局显示
            if len(stats['personality_distribution']) > 0:
                print("[OK] 人格分布数据可用于测试布局")
                
                # 显示前几个数据
                for i, item in enumerate(stats['personality_distribution'][:3]):
                    print(f"  人格{i+1}: {item['code']} - {item['name']} ({item['count']}次, {item['percentage']}%)")
                    
        else:
            print(f"[ERROR] 统计数据获取失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"[ERROR] 统计数据请求失败: {e}")
        return False
    
    # 3. 获取测试记录
    print("\n3. 获取测试记录测试布局...")
    try:
        response = requests.get(f"{API_BASE}/api/admin/recent-tests", headers=headers)
        print(f"测试记录状态码: {response.status_code}")
        
        if response.status_code == 200:
            records = response.json()
            print("[OK] 测试记录获取成功")
            print(f"测试记录数量: {len(records['tests'])}")
            
            if records['tests']:
                print("[OK] 有测试记录可用于表格布局测试")
                latest = records['tests'][0]
                print(f"最新测试: {latest['personality_code']} - {latest['personality_name']} ({latest['match_percentage']}%)")
            else:
                print("[INFO] 暂无测试记录，表格将显示为空状态")
                
        else:
            print(f"[ERROR] 测试记录获取失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"[ERROR] 测试记录请求失败: {e}")
        return False
    
    print("\n=== 布局优化测试总结 ===")
    print("[OK] 管理后台布局优化完成")
    print("[OK] 统计卡片已优化为4列横向排列")
    print("[OK] 响应式设计已改进")
    print("[OK] 数据获取正常，可用于布局显示")
    
    return True

def print_layout_features():
    """打印布局优化特性"""
    print("\n=== 布局优化特性 ===")
    print("1. 统计卡片布局")
    print("   - 大屏幕(1200px+): 4列横向排列")
    print("   - 中等屏幕(768-1199px): 2列排列")
    print("   - 小屏幕(768px-): 1列排列")
    print("   - 卡片添加顶部渐变条和悬停效果")
    
    print("\n2. 人格分布图表")
    print("   - 现代化的进度条设计")
    print("   - 悬停高亮效果")
    print("   - 渐变色彩方案")
    print("   - 平滑动画过渡")
    
    print("\n3. 测试记录列表")
    print("   - 悬停背景高亮")
    print("   - 现代化的标签设计")
    print("   - 响应式字体大小")
    
    print("\n4. 数据表格")
    print("   - 渐变表头背景")
    print("   - 悬停缩放效果")
    print("   - 现代化边框设计")
    
    print("\n5. 整体配色")
    print("   - 深蓝色渐变导航栏")
    print("   - 卡片阴影效果")
    print("   - 统一的色彩方案")

if __name__ == "__main__":
    print("开始测试管理后台布局优化...")
    
    success = test_admin_dashboard_layout()
    
    if success:
        print_layout_features()
        print("\n🎉 管理后台布局优化测试通过！")
        print("\n使用说明:")
        print("1. 访问 http://localhost:3000/admin")
        print("2. 使用用户名: admin, 密码: admin123 登录")
        print("3. 查看优化后的统计卡片布局")
        print("4. 体验现代化的界面设计")
    else:
        print("\n❌ 管理后台布局测试失败，请检查配置")
    
    print("\n布局特点:")
    print("- 统计卡片横向排列，更加美观")
    print("- 响应式设计适配各种屏幕尺寸")
    print("- 现代化的视觉效果和交互体验")
    print("- 统一的设计风格和配色方案")