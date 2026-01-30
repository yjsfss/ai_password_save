"""
快递信息识别器
"""
import re
from typing import Dict, Any
from ai.recognizer import BaseRecognizer
import config


class ExpressRecognizer(BaseRecognizer):
    """快递信息识别器"""
    
    def __init__(self):
        super().__init__()
        self.info_type = "express"
        self.keywords = ["快递", "包裹", "速运", "物流", "快运", "派送"]
        
        # 快递单号模式（各家快递公司的单号规则）
        self.tracking_patterns = [
            r'[A-Z]{2}\d{10,13}',  # 通用格式
            r'SF\d{12}',  # 顺丰
            r'\d{12,13}',  # 通用数字单号
            r'[A-Z]\d{12}',  # 单字母+数字
        ]
        
        # 手机号模式
        self.phone_pattern = r'1[3-9]\d{9}'
        
        # 地址模式（简化版）
        self.address_keywords = ['路', '街', '区', '号', '楼', '室', '栋', '单元']
    
    def _extract_data(self, text: str) -> Dict[str, Any]:
        """提取快递信息"""
        data = {}
        
        # 提取快递公司
        company = self._extract_company(text)
        if company:
            data['company'] = company
        
        # 提取快递单号
        tracking_number = self._extract_tracking_number(text)
        if tracking_number:
            data['number'] = tracking_number
        
        # 提取手机号
        phone = self._extract_phone(text)
        if phone:
            data['phone'] = phone
        
        # 提取联系人
        contact = self._extract_contact(text)
        if contact:
            data['contact'] = contact
        
        # 提取地址
        address = self._extract_address(text)
        if address:
            data['address'] = address
        
        return data
    
    def _extract_company(self, text: str) -> str:
        """提取快递公司"""
        for company in config.EXPRESS_COMPANIES:
            if company in text:
                # 返回标准化名称（完整名称）
                if company in ["顺丰", "SF Express"]:
                    return "顺丰速运"
                elif company in ["中通", "ZTO Express"]:
                    return "中通快递"
                elif company in ["圆通", "YTO Express"]:
                    return "圆通速递"
                elif company in ["申通", "STO Express"]:
                    return "申通快递"
                elif company in ["韵达", "Yunda Express"]:
                    return "韵达快递"
                elif company in ["百世", "Best Express"]:
                    return "百世快递"
                elif company in ["京东", "JD Logistics"]:
                    return "京东物流"
                elif company in ["EMS", "China Post", "邮政"]:
                    return "邮政EMS"
                elif company in ["德邦", "Deppon"]:
                    return "德邦快递"
                elif company in ["极兔", "J&T Express"]:
                    return "极兔速递"
                else:
                    return company
        return ""
    
    def _extract_tracking_number(self, text: str) -> str:
        """提取快递单号"""
        for pattern in self.tracking_patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0]
        return ""
    
    def _extract_phone(self, text: str) -> str:
        """提取手机号"""
        match = re.search(self.phone_pattern, text)
        return match.group(0) if match else ""
    
    def _extract_contact(self, text: str) -> str:
        """提取联系人姓名"""
        # 查找"联系"、"师傅"、"先生"、"女士"等关键词前的姓名
        patterns = [
            r'联系([^\s]{2,4}(?:师傅|先生|女士)?)',
            r'([^\s]{2,4}师傅)',
            r'([^\s]{2,4}(?:先生|女士))',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        
        return ""
    
    def _extract_address(self, text: str) -> str:
        """提取地址"""
        # 查找包含地址关键词的片段
        for keyword in self.address_keywords:
            pattern = rf'([^\s，。,\.]{3,30}{keyword}[^\s，。,\.]{0,10})'
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        
        # 尝试提取"已到达"或"送达"后的地址
        pattern = r'(?:已到达|送达)([^\s，,]{3,30})'
        match = re.search(pattern, text)
        if match:
            return match.group(1)
        
        return ""
