"""
安全加密模块
使用 AES-256 加密存储敏感数据
"""
import base64
import hashlib
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import os


class SecurityManager:
    """安全管理器"""
    
    def __init__(self):
        self._key = None
        self._salt = None
    
    def set_password(self, password: str, salt: bytes = None) -> bytes:
        """设置主密码并生成密钥"""
        if salt is None:
            salt = os.urandom(16)
        self._salt = salt
        
        # 使用 PBKDF2 从密码生成密钥
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=self._salt,
            iterations=100000,
            backend=default_backend()
        )
        self._key = kdf.derive(password.encode('utf-8'))
        return self._salt
    
    def get_salt(self) -> bytes:
        """获取盐值"""
        return self._salt
    
    def verify_password(self, password: str) -> bool:
        """验证密码"""
        if not self._salt:
            return False
        
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=self._salt,
            iterations=100000,
            backend=default_backend()
        )
        try:
            kdf.verify(password.encode('utf-8'), self._key)
            return True
        except Exception:
            return False
    
    def encrypt(self, data: str) -> str:
        """加密数据"""
        if not self._key:
            raise ValueError("密钥未设置，请先调用 set_password")
        
        # 生成随机 IV
        iv = os.urandom(16)
        
        # 创建加密器
        cipher = Cipher(
            algorithms.AES(self._key),
            modes.CBC(iv),
            backend=default_backend()
        )
        encryptor = cipher.encryptor()
        
        # 填充数据到 16 字节的倍数
        data_bytes = data.encode('utf-8')
        padding_length = 16 - (len(data_bytes) % 16)
        padded_data = data_bytes + bytes([padding_length] * padding_length)
        
        # 加密
        encrypted = encryptor.update(padded_data) + encryptor.finalize()
        
        # 返回 base64 编码的 IV + 密文
        result = iv + encrypted
        return base64.b64encode(result).decode('utf-8')
    
    def decrypt(self, encrypted_data: str) -> str:
        """解密数据"""
        if not self._key:
            raise ValueError("密钥未设置，请先调用 set_password")
        
        # 解码 base64
        encrypted_bytes = base64.b64decode(encrypted_data.encode('utf-8'))
        
        # 提取 IV 和密文
        iv = encrypted_bytes[:16]
        ciphertext = encrypted_bytes[16:]
        
        # 创建解密器
        cipher = Cipher(
            algorithms.AES(self._key),
            modes.CBC(iv),
            backend=default_backend()
        )
        decryptor = cipher.decryptor()
        
        # 解密
        decrypted_padded = decryptor.update(ciphertext) + decryptor.finalize()
        
        # 移除填充
        padding_length = decrypted_padded[-1]
        decrypted = decrypted_padded[:-padding_length]
        
        return decrypted.decode('utf-8')
    
    def is_locked(self) -> bool:
        """检查是否锁定（未设置密钥）"""
        return self._key is None
    
    def lock(self):
        """锁定（清除密钥）"""
        self._key = None
    
    @staticmethod
    def hash_password(password: str) -> str:
        """对密码进行哈希（用于验证）"""
        return hashlib.sha256(password.encode('utf-8')).hexdigest()
