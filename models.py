"""
数据模型层 - 定义各种信息类型的数据结构
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, Any, Optional
from datetime import datetime
import json


@dataclass
class BaseInfo:
    """信息基类"""
    info_type: str = ""
    raw_text: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    tags: list = field(default_factory=list)
    notes: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)
    
    def to_json(self) -> str:
        """转换为JSON字符串"""
        return json.dumps(self.to_dict(), ensure_ascii=False)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        """从字典创建实例"""
        return cls(**data)


@dataclass
class ExpressInfo(BaseInfo):
    """快递信息"""
    info_type: str = "快递"
    tracking_number: str = ""
    courier_company: str = ""
    recipient: str = ""
    phone: str = ""
    address: str = ""
    status: str = ""
    
    def get_display_title(self) -> str:
        """获取显示标题"""
        return f"{self.courier_company} - {self.tracking_number}"
    
    def get_summary(self) -> str:
        """获取摘要"""
        return f"收件人: {self.recipient} | 电话: {self.phone}"


@dataclass
class DatabaseInfo(BaseInfo):
    """数据库账号信息"""
    info_type: str = "数据库"
    db_type: str = ""
    host: str = ""
    port: str = ""
    username: str = ""
    password: str = ""
    database_name: str = ""
    
    def get_display_title(self) -> str:
        """获取显示标题"""
        return f"{self.db_type} - {self.host}"
    
    def get_summary(self) -> str:
        """获取摘要"""
        return f"用户: {self.username} | 数据库: {self.database_name}"


@dataclass
class BankCardInfo(BaseInfo):
    """银行卡信息"""
    info_type: str = "银行卡"
    card_number: str = ""
    bank_name: str = ""
    card_holder: str = ""
    expiry_date: str = ""
    cvv: str = ""
    
    def get_display_title(self) -> str:
        """获取显示标题"""
        masked = self.card_number[-4:] if len(self.card_number) >= 4 else self.card_number
        return f"{self.bank_name} - ****{masked}"
    
    def get_summary(self) -> str:
        """获取摘要"""
        return f"持卡人: {self.card_holder}"


@dataclass
class IDCardInfo(BaseInfo):
    """身份证信息"""
    info_type: str = "身份证"
    id_number: str = ""
    name: str = ""
    gender: str = ""
    birth_date: str = ""
    address: str = ""
    
    def get_display_title(self) -> str:
        """获取显示标题"""
        masked = self.id_number[:6] + "********" + self.id_number[-4:] if len(self.id_number) > 10 else self.id_number
        return f"身份证 - {masked}"
    
    def get_summary(self) -> str:
        """获取摘要"""
        return f"姓名: {self.name} | 性别: {self.gender}"


@dataclass
class SocialAccountInfo(BaseInfo):
    """社交账号信息"""
    info_type: str = "社交账号"
    platform: str = ""
    username: str = ""
    password: str = ""
    email: str = ""
    phone: str = ""
    
    def get_display_title(self) -> str:
        """获取显示标题"""
        return f"{self.platform} - {self.username}"
    
    def get_summary(self) -> str:
        """获取摘要"""
        return f"邮箱: {self.email} | 电话: {self.phone}"


@dataclass
class WiFiInfo(BaseInfo):
    """WiFi信息"""
    info_type: str = "WiFi"
    ssid: str = ""
    password: str = ""
    security_type: str = ""
    location: str = ""
    
    def get_display_title(self) -> str:
        """获取显示标题"""
        return f"WiFi - {self.ssid}"
    
    def get_summary(self) -> str:
        """获取摘要"""
        return f"位置: {self.location} | 加密: {self.security_type}"


@dataclass
class WebsiteAccountInfo(BaseInfo):
    """网站账号信息"""
    info_type: str = "网站账号"
    website: str = ""
    url: str = ""
    username: str = ""
    password: str = ""
    email: str = ""
    
    def get_display_title(self) -> str:
        """获取显示标题"""
        return f"{self.website} - {self.username}"
    
    def get_summary(self) -> str:
        """获取摘要"""
        return f"网址: {self.url}"


@dataclass
class CreditCardInfo(BaseInfo):
    """信用卡信息"""
    info_type: str = "信用卡"
    card_number: str = ""
    bank_name: str = ""
    card_holder: str = ""
    expiry_date: str = ""
    cvv: str = ""
    credit_limit: str = ""
    billing_date: str = ""
    
    def get_display_title(self) -> str:
        """获取显示标题"""
        masked = self.card_number[-4:] if len(self.card_number) >= 4 else self.card_number
        return f"{self.bank_name}信用卡 - ****{masked}"
    
    def get_summary(self) -> str:
        """获取摘要"""
        return f"持卡人: {self.card_holder} | 额度: {self.credit_limit}"


# 信息类型映射
INFO_TYPE_MAPPING = {
    "快递": ExpressInfo,
    "数据库": DatabaseInfo,
    "银行卡": BankCardInfo,
    "身份证": IDCardInfo,
    "社交账号": SocialAccountInfo,
    "WiFi": WiFiInfo,
    "网站账号": WebsiteAccountInfo,
    "信用卡": CreditCardInfo,
}


def create_info_from_dict(data: Dict[str, Any]) -> BaseInfo:
    """从字典创建信息对象"""
    info_type = data.get("info_type", "")
    info_class = INFO_TYPE_MAPPING.get(info_type, BaseInfo)
    return info_class.from_dict(data)
