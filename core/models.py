"""
数据模型定义
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, Optional
import json


@dataclass
class InfoItem:
    """信息项数据模型"""
    id: Optional[int] = None
    info_type: str = ""  # express, database, card, account
    title: str = ""
    data: Dict[str, Any] = field(default_factory=dict)
    tags: str = ""
    notes: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'id': self.id,
            'info_type': self.info_type,
            'title': self.title,
            'data': json.dumps(self.data, ensure_ascii=False),
            'tags': self.tags,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'InfoItem':
        """从字典创建"""
        item = cls()
        item.id = data.get('id')
        item.info_type = data.get('info_type', '')
        item.title = data.get('title', '')
        
        data_str = data.get('data', '{}')
        if isinstance(data_str, str):
            item.data = json.loads(data_str)
        else:
            item.data = data_str
            
        item.tags = data.get('tags', '')
        item.notes = data.get('notes', '')
        
        created_str = data.get('created_at')
        if created_str:
            item.created_at = datetime.fromisoformat(created_str)
            
        updated_str = data.get('updated_at')
        if updated_str:
            item.updated_at = datetime.fromisoformat(updated_str)
            
        return item
    
    def get_display_text(self) -> str:
        """获取显示文本"""
        type_names = {
            'express': '📦 快递',
            'database': '💾 数据库',
            'card': '💳 银行卡',
            'account': '🔐 账号'
        }
        type_text = type_names.get(self.info_type, self.info_type)
        return f"{type_text} - {self.title}"
    
    def get_summary(self) -> str:
        """获取摘要信息"""
        if self.info_type == 'express':
            company = self.data.get('company', '')
            number = self.data.get('number', '')
            return f"{company} {number}"
        elif self.info_type == 'database':
            db_type = self.data.get('db_type', '')
            host = self.data.get('host', '')
            return f"{db_type} @ {host}"
        elif self.info_type == 'card':
            bank = self.data.get('bank', '')
            card_number = self.data.get('card_number', '')
            masked = f"****{card_number[-4:]}" if len(card_number) >= 4 else card_number
            return f"{bank} {masked}"
        elif self.info_type == 'account':
            website = self.data.get('website', '')
            username = self.data.get('username', '')
            return f"{website} - {username}"
        return ""


@dataclass
class RecognitionResult:
    """识别结果数据模型"""
    info_type: str = ""
    confidence: float = 0.0  # 置信度 0-1
    data: Dict[str, Any] = field(default_factory=dict)
    matched_patterns: list = field(default_factory=list)
    
    def is_valid(self) -> bool:
        """判断识别结果是否有效"""
        return self.confidence > 0.5 and bool(self.data)
