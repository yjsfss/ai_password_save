import sqlite3
import json
import datetime
import os

class Database:
    """
    数据持久化模块：基于 SQLite 存储加密信息。
    """
    
    def __init__(self, db_path="vault.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            # 存储主密码哈希和全局盐
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS metadata (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )
            ''')
            # 存储敏感条目
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS entries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category TEXT,
                    title TEXT,
                    encrypted_content TEXT,
                    created_at TIMESTAMP
                )
            ''')
            conn.commit()

    def get_metadata(self, key):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT value FROM metadata WHERE key = ?', (key,))
            row = cursor.fetchone()
            return row[0] if row else None

    def set_metadata(self, key, value):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('INSERT OR REPLACE INTO metadata (key, value) VALUES (?, ?)', (key, value))
            conn.commit()

    def add_entry(self, category, title, encrypted_content):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO entries (category, title, encrypted_content, created_at)
                VALUES (?, ?, ?, ?)
            ''', (category, title, encrypted_content, datetime.datetime.now()))
            conn.commit()

    def get_all_entries(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT id, category, title, encrypted_content, created_at FROM entries ORDER BY created_at DESC')
            return cursor.fetchall()

    def delete_entry(self, entry_id):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM entries WHERE id = ?', (entry_id,))
            conn.commit()
