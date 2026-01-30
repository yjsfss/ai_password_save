import hashlib
import secrets
import base64
import os

class SecurityManager:
    """
    安全管理模块：负责密钥派生和加解密（基于标准库实现）。
    注意：在生成环境中建议使用 cryptography 库的 Fernet。
    """
    
    ITERATIONS = 100000
    
    @staticmethod
    def generate_salt():
        return secrets.token_bytes(16)

    @staticmethod
    def derive_key(password, salt):
        """通过 PBKDF2 派生密钥"""
        return hashlib.pbkdf2_hmac(
            'sha256', 
            password.encode(), 
            salt, 
            SecurityManager.ITERATIONS, 
            dklen=32
        )

    @staticmethod
    def hash_master_password(password, salt):
        """生成主密码的哈希用于验证登录"""
        key = hashlib.pbkdf2_hmac(
            'sha256', 
            password.encode(), 
            salt, 
            SecurityManager.ITERATIONS
        )
        return base64.b64encode(key).decode()

    @staticmethod
    def encrypt(plaintext, key):
        """
        基于标准库的简单多字节异或加密（Stream Cipher原理）。
        """
        plaintext_bytes = plaintext.encode()
        encrypted = bytearray()
        for i in range(len(plaintext_bytes)):
            # 循环使用 key 字节进行异或
            key_byte = key[i % len(key)]
            encrypted.append(plaintext_bytes[i] ^ key_byte)
        return base64.b64encode(encrypted).decode()

    @staticmethod
    def decrypt(ciphertext, key):
        """解密逻辑与加密相同"""
        ciphertext_bytes = base64.b64decode(ciphertext)
        decrypted = bytearray()
        for i in range(len(ciphertext_bytes)):
            key_byte = key[i % len(key)]
            decrypted.append(ciphertext_bytes[i] ^ key_byte)
        return decrypted.decode()

if __name__ == "__main__":
    # 测试
    mgr = SecurityManager()
    salt = mgr.generate_salt()
    pwd = "master_password"
    key = mgr.derive_key(pwd, salt)
    
    original = "Hello, secret world!"
    encrypted = mgr.encrypt(original, key)
    decrypted = mgr.decrypt(encrypted, key)
    
    print(f"Original: {original}")
    print(f"Encrypted: {encrypted}")
    print(f"Decrypted: {decrypted}")
    assert original == decrypted
