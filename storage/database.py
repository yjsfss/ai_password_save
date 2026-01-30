"""
数据库存储模块
使用 SQLite 存储加密后的数据
"""
import sqlite3
from typing import List, Optional, Dict, Any
from datetime import datetime
from pathlib import Path
from core.models import InfoItem
from core.security import SecurityManager
import config


class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self, db_path: Path = config.DB_PATH):
        self.db_path = db_path
        self.security = SecurityManager()
        self._init_database()
    
    def _init_database(self):
        """初始化数据库表"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 创建配置表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS config (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
            ''')
            
            # 创建信息表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS info_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    info_type TEXT NOT NULL,
                    title TEXT NOT NULL,
                    data TEXT NOT NULL,
                    tags TEXT,
                    notes TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            ''')
            
            # 创建索引
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_info_type 
                ON info_items(info_type)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_title 
                ON info_items(title)
            ''')
            
            conn.commit()
    
    def is_first_run(self) -> bool:
        """检查是否首次运行"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT value FROM config WHERE key = 'salt'")
            result = cursor.fetchone()
            return result is None
    
    def setup_password(self, password: str) -> bool:
        """设置主密码（首次运行）"""
        try:
            salt = self.security.set_password(password)
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT OR REPLACE INTO config (key, value) VALUES (?, ?)",
                    ('salt', salt.hex())
                )
                cursor.execute(
                    "INSERT OR REPLACE INTO config (key, value) VALUES (?, ?)",
                    ('password_hash', SecurityManager.hash_password(password))
                )
                conn.commit()
            
            return True
        except Exception as e:
            print(f"设置密码失败: {e}")
            return False
    
    def unlock(self, password: str) -> bool:
        """解锁数据库"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT value FROM config WHERE key = 'salt'")
                salt_result = cursor.fetchone()
                
                if not salt_result:
                    return False
                
                salt = bytes.fromhex(salt_result[0])
                self.security.set_password(password, salt)
                
                cursor.execute("SELECT value FROM config WHERE key = 'password_hash'")
                hash_result = cursor.fetchone()
                
                if not hash_result:
                    return False
                
                stored_hash = hash_result[0]
                password_hash = SecurityManager.hash_password(password)
                
                return stored_hash == password_hash
                
        except Exception as e:
            print(f"解锁失败: {e}")
            return False
    
    def lock(self):
        """锁定数据库"""
        self.security.lock()
    
    def is_locked(self) -> bool:
        """检查是否锁定"""
        return self.security.is_locked()
    
    def add_item(self, item: InfoItem) -> Optional[int]:
        """添加信息项"""
        if self.is_locked():
            raise RuntimeError("数据库已锁定，请先解锁")
        
        try:
            now = datetime.now()
            item.created_at = now
            item.updated_at = now
            
            # 加密敏感数据
            encrypted_data = self.security.encrypt(str(item.data))
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO info_items (info_type, title, data, tags, notes, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    item.info_type,
                    item.title,
                    encrypted_data,
                    item.tags,
                    item.notes,
                    now.isoformat(),
                    now.isoformat()
                ))
                conn.commit()
                return cursor.lastrowid
                
        except Exception as e:
            print(f"添加数据失败: {e}")
            return None
    
    def update_item(self, item: InfoItem) -> bool:
        """更新信息项"""
        if self.is_locked():
            raise RuntimeError("数据库已锁定，请先解锁")
        
        try:
            item.updated_at = datetime.now()
            
            # 加密敏感数据
            encrypted_data = self.security.encrypt(str(item.data))
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE info_items 
                    SET info_type = ?, title = ?, data = ?, tags = ?, notes = ?, updated_at = ?
                    WHERE id = ?
                ''', (
                    item.info_type,
                    item.title,
                    encrypted_data,
                    item.tags,
                    item.notes,
                    item.updated_at.isoformat(),
                    item.id
                ))
                conn.commit()
                return True
                
        except Exception as e:
            print(f"更新数据失败: {e}")
            return False
    
    def delete_item(self, item_id: int) -> bool:
        """删除信息项"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM info_items WHERE id = ?", (item_id,))
                conn.commit()
                return True
        except Exception as e:
            print(f"删除数据失败: {e}")
            return False
    
    def get_item(self, item_id: int) -> Optional[InfoItem]:
        """获取单个信息项"""
        if self.is_locked():
            raise RuntimeError("数据库已锁定，请先解锁")
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM info_items WHERE id = ?", (item_id,))
                row = cursor.fetchone()
                
                if not row:
                    return None
                
                item = InfoItem()
                item.id = row['id']
                item.info_type = row['info_type']
                item.title = row['title']
                item.tags = row['tags']
                item.notes = row['notes']
                item.created_at = datetime.fromisoformat(row['created_at'])
                item.updated_at = datetime.fromisoformat(row['updated_at'])
                
                # 解密数据
                encrypted_data = row['data']
                decrypted_data = self.security.decrypt(encrypted_data)
                item.data = eval(decrypted_data)
                
                return item
                
        except Exception as e:
            print(f"获取数据失败: {e}")
            return None
    
    def get_all_items(self, info_type: str = None) -> List[InfoItem]:
        """获取所有信息项"""
        if self.is_locked():
            raise RuntimeError("数据库已锁定，请先解锁")
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                if info_type:
                    cursor.execute(
                        "SELECT * FROM info_items WHERE info_type = ? ORDER BY updated_at DESC",
                        (info_type,)
                    )
                else:
                    cursor.execute("SELECT * FROM info_items ORDER BY updated_at DESC")
                
                rows = cursor.fetchall()
                items = []
                
                for row in rows:
                    item = InfoItem()
                    item.id = row['id']
                    item.info_type = row['info_type']
                    item.title = row['title']
                    item.tags = row['tags']
                    item.notes = row['notes']
                    item.created_at = datetime.fromisoformat(row['created_at'])
                    item.updated_at = datetime.fromisoformat(row['updated_at'])
                    
                    # 解密数据
                    encrypted_data = row['data']
                    decrypted_data = self.security.decrypt(encrypted_data)
                    item.data = eval(decrypted_data)
                    
                    items.append(item)
                
                return items
                
        except Exception as e:
            print(f"获取数据列表失败: {e}")
            return []
    
    def search_items(self, keyword: str) -> List[InfoItem]:
        """搜索信息项"""
        if self.is_locked():
            raise RuntimeError("数据库已锁定，请先解锁")
        
        try:
            all_items = self.get_all_items()
            results = []
            
            keyword_lower = keyword.lower()
            
            for item in all_items:
                if (keyword_lower in item.title.lower() or
                    keyword_lower in item.tags.lower() or
                    keyword_lower in item.notes.lower()):
                    results.append(item)
            
            return results
            
        except Exception as e:
            print(f"搜索失败: {e}")
            return []
