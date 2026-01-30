"""
识别器基类
"""
import re
from typing import Dict, Any, List
from core.models import RecognitionResult


class BaseRecognizer:
    """识别器基类"""
    
    def __init__(self):
        self.info_type = ""
        self.keywords = []
        self.patterns = {}
    
    def recognize(self, text: str) -> RecognitionResult:
        """
        识别文本
        返回识别结果
        """
        result = RecognitionResult()
        result.info_type = self.info_type
        
        # 检查关键词
        keyword_score = self._check_keywords(text)
        
        # 提取数据
        data = self._extract_data(text)
        
        if data:
            result.data = data
            result.confidence = keyword_score
            result.matched_patterns = list(data.keys())
        
        return result
    
    def _check_keywords(self, text: str) -> float:
        """检查关键词匹配度"""
        if not self.keywords:
            return 0.5
        
        matched = 0
        for keyword in self.keywords:
            if keyword in text:
                matched += 1
        
        if matched == 0:
            return 0.0
        
        return min(1.0, 0.5 + (matched / len(self.keywords)) * 0.5)
    
    def _extract_data(self, text: str) -> Dict[str, Any]:
        """
        从文本中提取数据
        子类应该重写此方法
        """
        data = {}
        
        for field, pattern in self.patterns.items():
            if isinstance(pattern, str):
                match = re.search(pattern, text)
                if match:
                    data[field] = match.group(1) if match.groups() else match.group(0)
            elif isinstance(pattern, list):
                for p in pattern:
                    match = re.search(p, text)
                    if match:
                        data[field] = match.group(1) if match.groups() else match.group(0)
                        break
        
        return data
    
    def _extract_with_context(self, text: str, keywords: List[str]) -> str:
        """根据上下文关键词提取内容"""
        for keyword in keywords:
            pattern = rf'{keyword}[：:]\s*([^\s,，。\n]+)'
            match = re.search(pattern, text)
            if match:
                return match.group(1)
            
            pattern = rf'{keyword}\s+([^\s,，。\n]+)'
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        
        return ""
