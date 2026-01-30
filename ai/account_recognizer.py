"""
网站账号识别器
"""
import re
from typing import Dict, Any
from ai.recognizer import BaseRecognizer


class AccountRecognizer(BaseRecognizer):
    """网站账号识别器"""
    
    def __init__(self):
        super().__init__()
        self.info_type = "account"
        self.keywords = ["账号", "密码", "登录", "用户名", "password", "username", "login"]
    
    def _extract_data(self, text: str) -> Dict[str, Any]:
        """提取账号信息"""
        data = {}
        
        # 提取网站名称
        website = self._extract_website(text)
        if website:
            data['website'] = website
        
        # 提取 URL
        url = self._extract_url(text)
        if url:
            data['url'] = url
        
        # 提取用户名
        username = self._extract_username(text)
        if username:
            data['username'] = username
        
        # 提取密码
        password = self._extract_password(text)
        if password:
            data['password'] = password
        
        # 提取邮箱
        email = self._extract_email(text)
        if email:
            data['email'] = email
        
        return data
    
    def _extract_website(self, text: str) -> str:
        """提取网站名称"""
        # 从 URL 中提取域名作为网站名称
        url = self._extract_url(text)
        if url:
            match = re.search(r'(?:https?://)?(?:www\.)?([^/\.]+)(?:\.[^/]+)', url)
            if match:
                return match.group(1).capitalize()
        
        # 查找"网站"、"平台"等关键词前的名称
        patterns = [
            r'([^\s]{2,10})(?:网站|平台|系统)',
            r'([^\s]{2,10})\s*(?:账号|登录)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        
        return ""
    
    def _extract_url(self, text: str) -> str:
        """提取 URL"""
        # URL 模式
        patterns = [
            r'https?://[^\s]+',
            r'www\.[^\s]+',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        
        # 使用关键词提取
        url = self._extract_with_context(text, ['url', 'URL', 'Url', '网址', '链接'])
        if url:
            return url
        
        return ""
    
    def _extract_username(self, text: str) -> str:
        """提取用户名"""
        keywords = ['username', 'user', 'Username', 'USER', '用户名', '账号', '账户']
        return self._extract_with_context(text, keywords)
    
    def _extract_password(self, text: str) -> str:
        """提取密码"""
        keywords = ['password', 'passwd', 'pwd', 'Password', 'PASSWORD', '密码']
        return self._extract_with_context(text, keywords)
    
    def _extract_email(self, text: str) -> str:
        """提取邮箱"""
        # 邮箱模式
        pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        match = re.search(pattern, text)
        return match.group(0) if match else ""
