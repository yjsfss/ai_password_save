"""
数据库账号识别器
"""
import re
from typing import Dict, Any
from ai.recognizer import BaseRecognizer
import config


class DatabaseRecognizer(BaseRecognizer):
    """数据库账号识别器"""
    
    def __init__(self):
        super().__init__()
        self.info_type = "database"
        self.keywords = ["数据库", "database", "DB", "mysql", "postgresql", "mongodb", "redis"]
    
    def _extract_data(self, text: str) -> Dict[str, Any]:
        """提取数据库信息"""
        data = {}
        
        # 提取数据库类型
        db_type = self._extract_db_type(text)
        if db_type:
            data['db_type'] = db_type
        
        # 提取主机地址
        host = self._extract_host(text)
        if host:
            data['host'] = host
        
        # 提取端口
        port = self._extract_port(text)
        if port:
            data['port'] = port
        
        # 提取用户名
        username = self._extract_username(text)
        if username:
            data['username'] = username
        
        # 提取密码
        password = self._extract_password(text)
        if password:
            data['password'] = password
        
        # 提取数据库名
        database = self._extract_database_name(text)
        if database:
            data['database'] = database
        
        return data
    
    def _extract_db_type(self, text: str) -> str:
        """提取数据库类型"""
        text_upper = text.upper()
        
        for db_type in config.DATABASE_TYPES:
            if db_type.upper() in text_upper:
                return db_type
        
        return ""
    
    def _extract_host(self, text: str) -> str:
        """提取主机地址"""
        # IP 地址模式
        ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
        match = re.search(ip_pattern, text)
        if match:
            return match.group(0)
        
        # 域名模式
        domain_pattern = r'\b[a-zA-Z0-9][-a-zA-Z0-9]{0,62}(?:\.[a-zA-Z0-9][-a-zA-Z0-9]{0,62})+\b'
        match = re.search(domain_pattern, text)
        if match:
            return match.group(0)
        
        # 使用关键词提取
        host = self._extract_with_context(text, ['host', 'Host', 'HOST', '主机', '地址'])
        if host:
            return host
        
        return ""
    
    def _extract_port(self, text: str) -> str:
        """提取端口号"""
        # 端口模式（1-65535）
        port_patterns = [
            r'port[：:]\s*(\d{1,5})',
            r'Port[：:]\s*(\d{1,5})',
            r'PORT[：:]\s*(\d{1,5})',
            r'端口[：:]\s*(\d{1,5})',
            r':(\d{4,5})\b',  # 常见的冒号+端口格式
        ]
        
        for pattern in port_patterns:
            match = re.search(pattern, text)
            if match:
                port = match.group(1)
                if 1 <= int(port) <= 65535:
                    return port
        
        return ""
    
    def _extract_username(self, text: str) -> str:
        """提取用户名"""
        keywords = ['user', 'username', 'User', 'Username', 'USER', '用户名', '账号', '用户']
        return self._extract_with_context(text, keywords)
    
    def _extract_password(self, text: str) -> str:
        """提取密码"""
        keywords = ['password', 'passwd', 'pwd', 'Password', 'PASSWORD', '密码']
        return self._extract_with_context(text, keywords)
    
    def _extract_database_name(self, text: str) -> str:
        """提取数据库名"""
        keywords = ['database', 'db', 'Database', 'DB', '库名', '数据库名']
        return self._extract_with_context(text, keywords)
