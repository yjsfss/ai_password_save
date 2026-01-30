"""
银行卡信息识别器
"""
import re
from typing import Dict, Any
from ai.recognizer import BaseRecognizer
import config


class CardRecognizer(BaseRecognizer):
    """银行卡信息识别器"""
    
    def __init__(self):
        super().__init__()
        self.info_type = "card"
        self.keywords = ["银行卡", "信用卡", "借记卡", "卡号", "bank card", "credit card"]
    
    def _extract_data(self, text: str) -> Dict[str, Any]:
        """提取银行卡信息"""
        data = {}
        
        # 提取银行名称
        bank = self._extract_bank(text)
        if bank:
            data['bank'] = bank
        
        # 提取卡号
        card_number = self._extract_card_number(text)
        if card_number:
            data['card_number'] = card_number
        
        # 提取持卡人
        cardholder = self._extract_cardholder(text)
        if cardholder:
            data['cardholder'] = cardholder
        
        # 提取有效期
        expiry = self._extract_expiry(text)
        if expiry:
            data['expiry'] = expiry
        
        # 提取 CVV
        cvv = self._extract_cvv(text)
        if cvv:
            data['cvv'] = cvv
        
        return data
    
    def _extract_bank(self, text: str) -> str:
        """提取银行名称"""
        for bank in config.BANKS:
            if bank in text:
                return bank
        
        # 检查是否包含"银行"关键词
        pattern = r'([^\s]{2,6}银行)'
        match = re.search(pattern, text)
        if match:
            return match.group(1)
        
        return ""
    
    def _extract_card_number(self, text: str) -> str:
        """提取银行卡号"""
        # 银行卡号通常是 16-19 位数字，可能包含空格或短横线
        patterns = [
            r'\b(\d{4}[\s\-]?\d{4}[\s\-]?\d{4}[\s\-]?\d{4}(?:[\s\-]?\d{1,3})?)\b',
            r'\b(\d{16,19})\b',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                # 移除空格和短横线
                card_number = re.sub(r'[\s\-]', '', match.group(1))
                if 16 <= len(card_number) <= 19:
                    return card_number
        
        return ""
    
    def _extract_cardholder(self, text: str) -> str:
        """提取持卡人姓名"""
        keywords = ['持卡人', '姓名', '户名', 'cardholder', 'name']
        return self._extract_with_context(text, keywords)
    
    def _extract_expiry(self, text: str) -> str:
        """提取有效期"""
        # 有效期格式：MM/YY 或 MM/YYYY
        patterns = [
            r'\b((?:0[1-9]|1[0-2])/(?:\d{2}|\d{4}))\b',
            r'有效期[：:]\s*((?:0[1-9]|1[0-2])/(?:\d{2}|\d{4}))',
            r'expiry[：:]\s*((?:0[1-9]|1[0-2])/(?:\d{2}|\d{4}))',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return ""
    
    def _extract_cvv(self, text: str) -> str:
        """提取 CVV 安全码"""
        patterns = [
            r'CVV[：:]\s*(\d{3})',
            r'cvv[：:]\s*(\d{3})',
            r'安全码[：:]\s*(\d{3})',
            r'验证码[：:]\s*(\d{3})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        
        return ""
