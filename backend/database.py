"""
SBTI 人格测试数据库模型
使用 SQLite 存储测试统计数据
"""

import sqlite3
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
import os

class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self, db_path: str = "sbti_stats.db"):
        """初始化数据库连接"""
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """初始化数据库表结构"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建测试记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS test_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT UNIQUE NOT NULL,
                personality_code TEXT NOT NULL,
                personality_name TEXT NOT NULL,
                match_percentage INTEGER NOT NULL,
                dimensions_json TEXT NOT NULL,
                user_agent TEXT,
                ip_address TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建管理员表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admin_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT DEFAULT 'admin',
                last_login TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建统计汇总表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE NOT NULL,
                total_tests INTEGER DEFAULT 0,
                unique_users INTEGER DEFAULT 0,
                personality_distribution TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建索引
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_test_records_created_at ON test_records(created_at)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_test_records_personality ON test_records(personality_code)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_daily_stats_date ON daily_stats(date)')
        
        # 重置默认管理员账号（用户名: admin，密码: admin123）
        # 密码哈希：admin123 的 SHA256 哈希值
        import hashlib
        admin_password_hash = hashlib.sha256('admin123'.encode()).hexdigest()
        
        # 先尝试插入，如果已存在则更新密码
        cursor.execute('SELECT id FROM admin_users WHERE username = ?', ('admin',))
        existing_admin = cursor.fetchone()
        
        if existing_admin:
            # 更新现有管理员的密码
            cursor.execute('''
                UPDATE admin_users 
                SET password_hash = ? 
                WHERE username = ?
            ''', (admin_password_hash, 'admin'))
        else:
            # 插入新的管理员账号
            cursor.execute('''
                INSERT INTO admin_users (username, password_hash) 
                VALUES (?, ?)
            ''', ('admin', admin_password_hash))
        
        conn.commit()
        conn.close()
    
    def record_test_result(self, session_id: str, personality_code: str, personality_name: str, 
                          match_percentage: int, dimensions: Dict[str, int], 
                          user_agent: str = None, ip_address: str = None) -> bool:
        """记录测试结果"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO test_records (session_id, personality_code, personality_name, 
                                        match_percentage, dimensions_json, user_agent, ip_address)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (session_id, personality_code, personality_name, match_percentage, 
                  json.dumps(dimensions), user_agent, ip_address))
            
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            # 会话ID已存在，更新记录
            return self.update_test_result(session_id, personality_code, personality_name, 
                                         match_percentage, dimensions, user_agent, ip_address)
        except Exception as e:
            print(f"记录测试结果失败: {e}")
            return False
    
    def update_test_result(self, session_id: str, personality_code: str, personality_name: str,
                          match_percentage: int, dimensions: Dict[str, int],
                          user_agent: str = None, ip_address: str = None) -> bool:
        """更新测试结果"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE test_records 
                SET personality_code = ?, personality_name = ?, match_percentage = ?, 
                    dimensions_json = ?, user_agent = ?, ip_address = ?, updated_at = ?
                WHERE session_id = ?
            ''', (personality_code, personality_name, match_percentage, json.dumps(dimensions),
                  user_agent, ip_address, datetime.now(), session_id))
            
            conn.commit()
            conn.close()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"更新测试结果失败: {e}")
            return False
    
    def get_test_statistics(self, days: int = 30) -> Dict[str, Any]:
        """获取测试统计信息"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 总测试次数
            cursor.execute('SELECT COUNT(*) as total FROM test_records')
            total_tests = cursor.fetchone()[0]
            
            # 最近30天的测试次数
            cursor.execute('''
                SELECT COUNT(*) as recent_tests 
                FROM test_records 
                WHERE created_at >= datetime('now', '-{} days')
            '''.format(days))
            recent_tests = cursor.fetchone()[0]
            
            # 独立用户数（基于IP地址）
            cursor.execute('SELECT COUNT(DISTINCT ip_address) as unique_users FROM test_records')
            unique_users = cursor.fetchone()[0]
            
            # 最近30天的独立用户数
            cursor.execute('''
                SELECT COUNT(DISTINCT ip_address) as recent_unique_users 
                FROM test_records 
                WHERE created_at >= datetime('now', '-{} days')
            '''.format(days))
            recent_unique_users = cursor.fetchone()[0]
            
            # 人格分布统计
            cursor.execute('''
                SELECT personality_code, personality_name, COUNT(*) as count 
                FROM test_records 
                GROUP BY personality_code, personality_name 
                ORDER BY count DESC
            ''')
            personality_stats = []
            for row in cursor.fetchall():
                personality_stats.append({
                    'code': row[0],
                    'name': row[1],
                    'count': row[2],
                    'percentage': round((row[2] / total_tests * 100) if total_tests > 0 else 0, 2)
                })
            
            # 每日测试趋势（最近30天）
            cursor.execute('''
                SELECT DATE(created_at) as date, COUNT(*) as count 
                FROM test_records 
                WHERE created_at >= datetime('now', '-30 days')
                GROUP BY DATE(created_at)
                ORDER BY date DESC
            ''')
            daily_trend = []
            for row in cursor.fetchall():
                daily_trend.append({
                    'date': row[0],
                    'count': row[1]
                })
            
            conn.close()
            
            return {
                'total_tests': total_tests,
                'recent_tests': recent_tests,
                'unique_users': unique_users,
                'recent_unique_users': recent_unique_users,
                'personality_distribution': personality_stats,
                'daily_trend': daily_trend,
                'statistics_period_days': days
            }
        except Exception as e:
            print(f"获取统计信息失败: {e}")
            return {}
    
    def get_recent_tests(self, limit: int = 50) -> List[Dict[str, Any]]:
        """获取最近的测试记录"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row  # 使结果可以按列名访问
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT session_id, personality_code, personality_name, match_percentage, 
                       dimensions_json, created_at
                FROM test_records 
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (limit,))
            
            results = []
            for row in cursor.fetchall():
                results.append({
                    'session_id': row['session_id'],
                    'personality_code': row['personality_code'],
                    'personality_name': row['personality_name'],
                    'match_percentage': row['match_percentage'],
                    'dimensions': json.loads(row['dimensions_json']),
                    'created_at': row['created_at']
                })
            
            conn.close()
            return results
        except Exception as e:
            print(f"获取最近测试记录失败: {e}")
            return []
    
    def verify_admin(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """验证管理员身份"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, username, role, created_at 
                FROM admin_users 
                WHERE username = ? AND password_hash = ?
            ''', (username, password))
            
            result = cursor.fetchone()
            if result:
                # 更新最后登录时间
                cursor.execute('''
                    UPDATE admin_users 
                    SET last_login = ? 
                    WHERE id = ?
                ''', (datetime.now(), result['id']))
                conn.commit()
                
                admin_data = {
                    'id': result['id'],
                    'username': result['username'],
                    'role': result['role'],
                    'created_at': result['created_at'],
                    'last_login': datetime.now()
                }
                
                conn.close()
                return admin_data
            
            conn.close()
            return None
        except Exception as e:
            print(f"管理员验证失败: {e}")
            return None
    
    def cleanup_old_data(self, days_to_keep: int = 90) -> int:
        """清理旧数据"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                DELETE FROM test_records 
                WHERE created_at < datetime('now', '-{} days')
            '''.format(days_to_keep))
            
            deleted_count = cursor.rowcount
            conn.commit()
            conn.close()
            
            return deleted_count
        except Exception as e:
            print(f"清理旧数据失败: {e}")
            return 0
    
    def get_database_stats(self) -> Dict[str, Any]:
        """获取数据库统计信息"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 数据库文件大小
            db_size = os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0
            
            # 表记录数
            tables = ['test_records', 'admin_users', 'daily_stats']
            table_stats = {}
            
            for table in tables:
                cursor.execute(f'SELECT COUNT(*) FROM {table}')
                count = cursor.fetchone()[0]
                table_stats[table] = count
            
            # 数据库创建时间
            cursor.execute("SELECT MIN(created_at) FROM test_records")
            first_record = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'db_size_bytes': db_size,
                'db_size_mb': round(db_size / (1024 * 1024), 2),
                'table_stats': table_stats,
                'first_record_date': first_record,
                'db_path': self.db_path
            }
        except Exception as e:
            print(f"获取数据库统计失败: {e}")
            return {}

# 全局数据库实例
db_manager = DatabaseManager()