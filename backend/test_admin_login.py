#!/usr/bin/env python3
"""
测试管理员登录功能
"""

import hashlib
import sqlite3
import json
from datetime import datetime

def test_admin_login():
    """测试管理员登录功能"""
    
    # 计算 admin123 的 SHA256 哈希值
    password = "admin123"
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    print(f"密码: {password}")
    print(f"SHA256 哈希: {password_hash}")
    
    # 检查数据库中的管理员账号
    try:
        conn = sqlite3.connect('sbti_stats.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # 查询管理员账号
        cursor.execute('SELECT id, username, password_hash FROM admin_users WHERE username = ?', ('admin',))
        admin = cursor.fetchone()
        
        if admin:
            print(f"找到管理员账号: {admin['username']}")
            print(f"数据库中的哈希: {admin['password_hash']}")
            print(f"计算的哈希: {password_hash}")
            print(f"哈希匹配: {admin['password_hash'] == password_hash}")
        else:
            print("未找到管理员账号")
            
            # 插入管理员账号
            cursor.execute('''
                INSERT INTO admin_users (username, password_hash) 
                VALUES (?, ?)
            ''', ('admin', password_hash))
            conn.commit()
            print("已插入管理员账号")
        
        conn.close()
        
    except Exception as e:
        print(f"数据库错误: {e}")

def test_password_hash():
    """测试不同的哈希方法"""
    password = "admin123"
    
    # SHA256
    sha256_hash = hashlib.sha256(password.encode()).hexdigest()
    print(f"SHA256: {sha256_hash}")
    
    # MD5（不推荐，仅作对比）
    md5_hash = hashlib.md5(password.encode()).hexdigest()
    print(f"MD5: {md5_hash}")

if __name__ == "__main__":
    print("=== 管理员登录测试 ===")
    test_admin_login()
    print("\n=== 哈希算法测试 ===")
    test_password_hash()