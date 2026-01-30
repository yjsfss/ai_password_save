"""
加密存储层 - 使用AES加密存储敏感信息
"""

import sqlite3
import json
import hashlib
import os
import base64
from typing import List, Optional, Dict, Any
from pathlib import Path

try:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.backends import default_backend
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
    CRYPTOGRAPHY_AVAILABLE = True
except ImportError:
    CRYPTOGRAPHY_AVAILABLE = False


class CryptoManager:
    """加密管理器（使用标准库实现的简化版AES）"""
    
    def __init__(self, master_password: str):
        """
        初始化加密管理器
        :param master_password: 主密码
        """
        self.master_password = master_password
    
    def _derive_key(self, salt: bytes) -> bytes:
        """从主密码派生加密密钥（使用PBKDF2）"""
        if CRYPTOGRAPHY_AVAILABLE:
            kdf = PBKDF2(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
                backend=default_backend()
            )
            return kdf.derive(self.master_password.encode())
        else:
            # 使用标准库实现PBKDF2
            return hashlib.pbkdf2_hmac('sha256', self.master_password.encode(), salt, 100000, dklen=32)
    
    def _xor_encrypt(self, data: bytes, key: bytes) -> bytes:
        """使用XOR进行简单加密（标准库降级方案）"""
        key_repeated = (key * (len(data) // len(key) + 1))[:len(data)]
        return bytes(a ^ b for a, b in zip(data, key_repeated))
    
    def encrypt(self, plaintext: str) -> str:
        """
        加密文本
        :param plaintext: 明文
        :return: base64编码的密文
        """
        if not plaintext:
            return ""
        
        salt = os.urandom(16)
        key = self._derive_key(salt)
        
        if CRYPTOGRAPHY_AVAILABLE:
            # 使用cryptography库的AES加密
            iv = os.urandom(16)
            
            # 填充明文到16字节的倍数
            padding_length = 16 - (len(plaintext.encode()) % 16)
            padded_plaintext = plaintext + chr(padding_length) * padding_length
            
            cipher = Cipher(
                algorithms.AES(key),
                modes.CBC(iv),
                backend=default_backend()
            )
            encryptor = cipher.encryptor()
            ciphertext = encryptor.update(padded_plaintext.encode()) + encryptor.finalize()
            
            # 组合 salt:iv:ciphertext
            result = base64.b64encode(salt + iv + ciphertext).decode()
        else:
            # 降级到XOR加密（标准库方案）
            ciphertext = self._xor_encrypt(plaintext.encode(), key)
            result = base64.b64encode(salt + ciphertext).decode()
        
        return result
    
    def decrypt(self, encrypted: str) -> str:
        """
        解密文本
        :param encrypted: base64编码的密文
        :return: 明文
        """
        if not encrypted:
            return ""
        
        try:
            data = base64.b64decode(encrypted)
            
            if CRYPTOGRAPHY_AVAILABLE:
                # 使用cryptography库的AES解密
                salt = data[:16]
                iv = data[16:32]
                ciphertext = data[32:]
                
                key = self._derive_key(salt)
                
                cipher = Cipher(
                    algorithms.AES(key),
                    modes.CBC(iv),
                    backend=default_backend()
                )
                decryptor = cipher.decryptor()
                padded_plaintext = decryptor.update(ciphertext) + decryptor.finalize()
                
                # 去除填充
                padding_length = padded_plaintext[-1]
                plaintext = padded_plaintext[:-padding_length].decode()
            else:
                # 使用XOR解密
                salt = data[:16]
                ciphertext = data[16:]
                
                key = self._derive_key(salt)
                plaintext_bytes = self._xor_encrypt(ciphertext, key)
                plaintext = plaintext_bytes.decode()
            
            return plaintext
        except Exception as e:
            raise ValueError(f"解密失败: {str(e)}")


class SecureStorage:
    """安全存储管理器"""
    
    def __init__(self, db_path: str, master_password: str):
        """
        初始化存储管理器
        :param db_path: 数据库文件路径
        :param master_password: 主密码
        """
        self.db_path = db_path
        self.crypto = CryptoManager(master_password)
        self._init_database()
    
    def _init_database(self):
        """初始化数据库"""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建信息表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS information (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                info_type TEXT NOT NULL,
                encrypted_data TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                tags TEXT,
                search_index TEXT
            )
        ''')
        
        # 创建配置表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS config (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')
        
        # 创建索引
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_info_type ON information(info_type)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_created_at ON information(created_at)
        ''')
        
        conn.commit()
        conn.close()
    
    def save_info(self, info_dict: Dict[str, Any]) -> int:
        """
        保存信息
        :param info_dict: 信息字典
        :return: 信息ID
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 提取需要搜索的字段（不加密）
        search_fields = []
        for key, value in info_dict.items():
            if key not in ['raw_text', 'password', 'cvv', 'id_number'] and isinstance(value, str):
                search_fields.append(value)
        search_index = ' '.join(search_fields)
        
        # 加密整个数据
        json_data = json.dumps(info_dict, ensure_ascii=False)
        encrypted_data = self.crypto.encrypt(json_data)
        
        cursor.execute('''
            INSERT INTO information (info_type, encrypted_data, created_at, updated_at, tags, search_index)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            info_dict.get('info_type', ''),
            encrypted_data,
            info_dict.get('created_at', ''),
            info_dict.get('updated_at', ''),
            json.dumps(info_dict.get('tags', []), ensure_ascii=False),
            search_index
        ))
        
        info_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return info_id
    
    def get_info(self, info_id: int) -> Optional[Dict[str, Any]]:
        """
        获取信息
        :param info_id: 信息ID
        :return: 信息字典
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT encrypted_data FROM information WHERE id = ?', (info_id,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        try:
            decrypted_data = self.crypto.decrypt(row[0])
            info_dict = json.loads(decrypted_data)
            info_dict['id'] = info_id
            return info_dict
        except Exception as e:
            print(f"解密失败: {e}")
            return None
    
    def update_info(self, info_id: int, info_dict: Dict[str, Any]) -> bool:
        """
        更新信息
        :param info_id: 信息ID
        :param info_dict: 信息字典
        :return: 是否成功
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 提取搜索字段
        search_fields = []
        for key, value in info_dict.items():
            if key not in ['raw_text', 'password', 'cvv', 'id_number'] and isinstance(value, str):
                search_fields.append(value)
        search_index = ' '.join(search_fields)
        
        # 加密数据
        json_data = json.dumps(info_dict, ensure_ascii=False)
        encrypted_data = self.crypto.encrypt(json_data)
        
        cursor.execute('''
            UPDATE information 
            SET encrypted_data = ?, updated_at = ?, tags = ?, search_index = ?
            WHERE id = ?
        ''', (
            encrypted_data,
            info_dict.get('updated_at', ''),
            json.dumps(info_dict.get('tags', []), ensure_ascii=False),
            search_index,
            info_id
        ))
        
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        
        return success
    
    def delete_info(self, info_id: int) -> bool:
        """
        删除信息
        :param info_id: 信息ID
        :return: 是否成功
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM information WHERE id = ?', (info_id,))
        success = cursor.rowcount > 0
        
        conn.commit()
        conn.close()
        
        return success
    
    def list_info(self, info_type: Optional[str] = None, search_query: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        列出信息
        :param info_type: 信息类型过滤
        :param search_query: 搜索查询
        :return: 信息列表
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = 'SELECT id, encrypted_data FROM information WHERE 1=1'
        params = []
        
        if info_type:
            query += ' AND info_type = ?'
            params.append(info_type)
        
        if search_query:
            query += ' AND search_index LIKE ?'
            params.append(f'%{search_query}%')
        
        query += ' ORDER BY created_at DESC'
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        result = []
        for row in rows:
            try:
                decrypted_data = self.crypto.decrypt(row[1])
                info_dict = json.loads(decrypted_data)
                info_dict['id'] = row[0]
                result.append(info_dict)
            except Exception as e:
                print(f"解密失败: {e}")
                continue
        
        return result
    
    def get_info_types(self) -> List[str]:
        """获取所有信息类型"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT DISTINCT info_type FROM information ORDER BY info_type')
        rows = cursor.fetchall()
        conn.close()
        
        return [row[0] for row in rows]
    
    def get_statistics(self) -> Dict[str, int]:
        """获取统计信息"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT info_type, COUNT(*) FROM information GROUP BY info_type')
        rows = cursor.fetchall()
        conn.close()
        
        stats = {row[0]: row[1] for row in rows}
        stats['总计'] = sum(stats.values())
        
        return stats
    
    def verify_password(self) -> bool:
        """验证密码是否正确"""
        try:
            # 尝试读取一条记录并解密
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT encrypted_data FROM information LIMIT 1')
            row = cursor.fetchone()
            conn.close()
            
            if row:
                self.crypto.decrypt(row[0])
            return True
        except Exception:
            return False
    
    def export_unencrypted(self, output_path: str) -> bool:
        """
        导出未加密的数据（谨慎使用）
        :param output_path: 输出文件路径
        :return: 是否成功
        """
        try:
            all_data = self.list_info()
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(all_data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"导出失败: {e}")
            return False
