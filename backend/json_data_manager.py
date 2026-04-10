"""
SBTI 人格测试JSON数据管理器
使用JSON文件存储测试统计数据，替代SQLite数据库
"""

import json
import os
import uuid
import hashlib
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path

class JsonDataManager:
    """JSON数据管理器"""
    
    def __init__(self, data_dir: str = "data"):
        """初始化数据管理器"""
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # 定义文件路径
        self.test_records_file = self.data_dir / "test_records.json"
        self.admin_users_file = self.data_dir / "admin_users.json"
        self.stats_file = self.data_dir / "stats.json"
        
        self.init_data_files()
    
    def init_data_files(self):
        """初始化数据文件"""
        # 初始化测试记录文件
        if not self.test_records_file.exists():
            self._save_json(self.test_records_file, {
                "records": [],
                "metadata": {
                    "created_at": datetime.now().isoformat(),
                    "updated_at": datetime.now().isoformat(),
                    "total_count": 0
                }
            })
        
        # 初始化管理员用户文件（仅存储管理员信息，不包含密码）
        if not self.admin_users_file.exists():
            self._save_json(self.admin_users_file, {
                "users": [
                    {
                        "id": 1,
                        "username": "admin",
                        "role": "admin",
                        "created_at": datetime.now().isoformat(),
                        "last_login": None
                    }
                ],
                "metadata": {
                    "created_at": datetime.now().isoformat(),
                    "updated_at": datetime.now().isoformat()
                }
            })
        
        # 初始化统计数据文件
        if not self.stats_file.exists():
            self._save_json(self.stats_file, {
                "daily_stats": {},
                "personality_distribution": {},
                "metadata": {
                    "created_at": datetime.now().isoformat(),
                    "updated_at": datetime.now().isoformat()
                }
            })
    
    def _load_json(self, file_path: Path) -> Dict[str, Any]:
        """加载JSON文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载JSON文件失败 {file_path}: {e}")
            return {}
    
    def _save_json(self, file_path: Path, data: Dict[str, Any]):
        """保存JSON文件"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存JSON文件失败 {file_path}: {e}")
    
    def record_test_result(self, session_id: str, personality_code: str, personality_name: str, 
                          match_percentage: int, dimensions: Dict[str, int], 
                          user_agent: str = None, ip_address: str = None) -> bool:
        """记录测试结果"""
        try:
            data = self._load_json(self.test_records_file)
            
            # 检查是否已存在相同的会话ID
            existing_record = None
            for record in data.get("records", []):
                if record.get("session_id") == session_id:
                    existing_record = record
                    break
            
            new_record = {
                "session_id": session_id,
                "personality_code": personality_code,
                "personality_name": personality_name,
                "match_percentage": match_percentage,
                "dimensions": dimensions,
                "user_agent": user_agent,
                "ip_address": ip_address,
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            if existing_record:
                # 更新现有记录
                for i, record in enumerate(data["records"]):
                    if record["session_id"] == session_id:
                        data["records"][i] = new_record
                        break
            else:
                # 添加新记录
                data["records"].append(new_record)
                data["metadata"]["total_count"] = len(data["records"])
            
            data["metadata"]["updated_at"] = datetime.now().isoformat()
            self._save_json(self.test_records_file, data)
            
            # 更新统计数据
            self._update_statistics(personality_code, personality_name)
            
            return True
        except Exception as e:
            print(f"记录测试结果失败: {e}")
            return False
    
    def _update_statistics(self, personality_code: str, personality_name: str):
        """更新统计数据"""
        try:
            stats_data = self._load_json(self.stats_file)
            today = datetime.now().date().isoformat()
            
            # 更新每日统计
            if today not in stats_data["daily_stats"]:
                stats_data["daily_stats"][today] = {
                    "total_tests": 0,
                    "unique_users": 0,
                    "created_at": datetime.now().isoformat()
                }
            stats_data["daily_stats"][today]["total_tests"] += 1
            
            # 更新人格分布统计
            if personality_code not in stats_data["personality_distribution"]:
                stats_data["personality_distribution"][personality_code] = {
                    "name": personality_name,
                    "count": 0,
                    "first_seen": datetime.now().isoformat()
                }
            stats_data["personality_distribution"][personality_code]["count"] += 1
            stats_data["personality_distribution"][personality_code]["last_seen"] = datetime.now().isoformat()
            
            stats_data["metadata"]["updated_at"] = datetime.now().isoformat()
            self._save_json(self.stats_file, stats_data)
            
        except Exception as e:
            print(f"更新统计数据失败: {e}")
    
    def get_test_statistics(self, days: int = 30) -> Dict[str, Any]:
        """获取测试统计信息"""
        try:
            test_data = self._load_json(self.test_records_file)
            stats_data = self._load_json(self.stats_file)
            
            total_tests = len(test_data.get("records", []))
            
            # 计算最近30天的数据
            recent_tests = 0
            recent_unique_users = set()
            
            cutoff_date = datetime.now().timestamp() - (days * 24 * 3600)
            
            for record in test_data.get("records", []):
                record_date = datetime.fromisoformat(record["created_at"]).timestamp()
                if record_date >= cutoff_date:
                    recent_tests += 1
                    if record.get("ip_address"):
                        recent_unique_users.add(record["ip_address"])
            
            # 独立用户数（基于IP地址）
            unique_users = set()
            for record in test_data.get("records", []):
                if record.get("ip_address"):
                    unique_users.add(record["ip_address"])
            
            # 人格分布统计
            personality_stats = []
            for code, info in stats_data.get("personality_distribution", {}).items():
                percentage = round((info["count"] / total_tests * 100) if total_tests > 0 else 0, 2)
                personality_stats.append({
                    "code": code,
                    "name": info["name"],
                    "count": info["count"],
                    "percentage": percentage
                })
            
            # 按数量排序
            personality_stats.sort(key=lambda x: x["count"], reverse=True)
            
            # 每日测试趋势（最近30天）
            daily_trend = []
            daily_stats = stats_data.get("daily_stats", {})
            
            # 获取最近30天的日期
            for i in range(days):
                date = datetime.fromtimestamp(cutoff_date + (i * 24 * 3600)).date().isoformat()
                if date in daily_stats:
                    daily_trend.append({
                        "date": date,
                        "count": daily_stats[date]["total_tests"]
                    })
                else:
                    daily_trend.append({
                        "date": date,
                        "count": 0
                    })
            
            daily_trend.sort(key=lambda x: x["date"], reverse=True)
            
            return {
                "total_tests": total_tests,
                "recent_tests": recent_tests,
                "unique_users": len(unique_users),
                "recent_unique_users": len(recent_unique_users),
                "personality_distribution": personality_stats,
                "daily_trend": daily_trend,
                "statistics_period_days": days
            }
        except Exception as e:
            print(f"获取统计信息失败: {e}")
            return {}
    
    def get_recent_tests(self, limit: int = 50) -> List[Dict[str, Any]]:
        """获取最近的测试记录"""
        try:
            data = self._load_json(self.test_records_file)
            records = data.get("records", [])
            
            # 按创建时间排序（最新的在前）
            records.sort(key=lambda x: x.get("created_at", ""), reverse=True)
            
            # 返回指定数量的记录
            recent_records = records[:limit]
            
            # 格式化数据
            results = []
            for record in recent_records:
                results.append({
                    "session_id": record.get("session_id"),
                    "personality_code": record.get("personality_code"),
                    "personality_name": record.get("personality_name"),
                    "match_percentage": record.get("match_percentage"),
                    "dimensions": record.get("dimensions", {}),
                    "created_at": record.get("created_at")
                })
            
            return results
        except Exception as e:
            print(f"获取最近测试记录失败: {e}")
            return []
    
    def update_admin_login_time(self, username: str) -> bool:
        """更新管理员最后登录时间"""
        try:
            data = self._load_json(self.admin_users_file)
            
            for user in data.get("users", []):
                if user["username"] == username:
                    user["last_login"] = datetime.now().isoformat()
                    data["metadata"]["updated_at"] = datetime.now().isoformat()
                    self._save_json(self.admin_users_file, data)
                    return True
            
            return False
        except Exception as e:
            print(f"更新管理员登录时间失败: {e}")
            return False
    
    def cleanup_old_data(self, days_to_keep: int = 90) -> int:
        """清理旧数据"""
        try:
            data = self._load_json(self.test_records_file)
            records = data.get("records", [])
            
            cutoff_date = datetime.now().timestamp() - (days_to_keep * 24 * 3600)
            
            # 过滤旧记录
            new_records = []
            deleted_count = 0
            
            for record in records:
                record_date = datetime.fromisoformat(record["created_at"]).timestamp()
                if record_date >= cutoff_date:
                    new_records.append(record)
                else:
                    deleted_count += 1
            
            # 保存清理后的数据
            data["records"] = new_records
            data["metadata"]["total_count"] = len(new_records)
            data["metadata"]["updated_at"] = datetime.now().isoformat()
            self._save_json(self.test_records_file, data)
            
            return deleted_count
        except Exception as e:
            print(f"清理旧数据失败: {e}")
            return 0
    
    def get_database_stats(self) -> Dict[str, Any]:
        """获取数据库统计信息"""
        try:
            test_data = self._load_json(self.test_records_file)
            admin_data = self._load_json(self.admin_users_file)
            stats_data = self._load_json(self.stats_file)
            
            # 计算文件大小
            total_size = 0
            file_sizes = {}
            
            for file_path in [self.test_records_file, self.admin_users_file, self.stats_file]:
                if file_path.exists():
                    size = file_path.stat().st_size
                    total_size += size
                    file_sizes[file_path.stem] = size
            
            # 获取第一条记录的日期
            first_record_date = None
            if test_data.get("records"):
                first_record = min(test_data["records"], key=lambda x: x["created_at"])
                first_record_date = first_record["created_at"]
            
            return {
                "db_size_bytes": total_size,
                "db_size_mb": round(total_size / (1024 * 1024), 2),
                "table_stats": {
                    "test_records": test_data.get("metadata", {}).get("total_count", 0),
                    "admin_users": len(admin_data.get("users", [])),
                    "daily_stats": len(stats_data.get("daily_stats", {}))
                },
                "first_record_date": first_record_date,
                "db_path": str(self.data_dir)
            }
        except Exception as e:
            print(f"获取数据库统计失败: {e}")
            return {}

# 全局数据管理器实例
json_data_manager = JsonDataManager()