"""
智能识别引擎 - 自动识别文本类型并提取字段
"""

import re
from typing import Dict, Any, Optional, Tuple, List
from models import (
    ExpressInfo, DatabaseInfo, BankCardInfo, IDCardInfo,
    SocialAccountInfo, WiFiInfo, WebsiteAccountInfo, CreditCardInfo
)


class RecognitionEngine:
    """智能识别引擎"""
    
    # 快递公司关键词映射
    COURIER_KEYWORDS = {
        "顺丰": ["顺丰", "SF"],
        "申通": ["申通", "STO"],
        "圆通": ["圆通", "YTO"],
        "中通": ["中通", "ZTO"],
        "韵达": ["韵达", "YUNDA"],
        "百世": ["百世", "BEST"],
        "京东": ["京东", "JD"],
        "邮政": ["邮政", "EMS", "中国邮政"],
        "德邦": ["德邦"],
        "天天": ["天天快递"],
    }
    
    # 数据库类型关键词
    DATABASE_KEYWORDS = ["mysql", "postgresql", "postgres", "oracle", "sqlserver", "mongodb", "redis", "数据库", "db"]
    
    # 社交平台关键词
    SOCIAL_PLATFORMS = ["微信", "wechat", "qq", "微博", "weibo", "抖音", "douyin", "facebook", "twitter", "instagram"]
    
    def recognize(self, text: str) -> Tuple[Optional[Any], float]:
        """
        识别文本类型并提取信息
        返回: (信息对象, 置信度)
        """
        text = text.strip()
        if not text:
            return None, 0.0
        
        # 按照优先级尝试各种识别器
        recognizers = [
            (self._recognize_express, "快递"),
            (self._recognize_database, "数据库"),
            (self._recognize_id_card, "身份证"),
            (self._recognize_bank_card, "银行卡"),
            (self._recognize_wifi, "WiFi"),
            (self._recognize_social_account, "社交账号"),
            (self._recognize_website_account, "网站账号"),
        ]
        
        best_result = None
        best_confidence = 0.0
        
        for recognizer, info_type in recognizers:
            result, confidence = recognizer(text)
            if confidence > best_confidence:
                best_confidence = confidence
                best_result = result
        
        return best_result, best_confidence
    
    def _recognize_express(self, text: str) -> Tuple[Optional[ExpressInfo], float]:
        """识别快递信息"""
        confidence = 0.0
        
        # 检测快递公司关键词
        courier_company = ""
        for company, keywords in self.COURIER_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text:
                    courier_company = company
                    confidence += 0.3
                    break
            if courier_company:
                break
        
        # 提取快递单号（常见格式：10-15位数字/字母组合）
        tracking_patterns = [
            r'[A-Z]{2}\d{10,15}',  # 如：SF1234567890123
            r'\d{12,15}',           # 纯数字单号
            r'[A-Z0-9]{10,20}',    # 字母数字混合
        ]
        
        tracking_number = ""
        for pattern in tracking_patterns:
            match = re.search(pattern, text)
            if match:
                tracking_number = match.group()
                confidence += 0.3
                break
        
        # 提取电话号码
        phone_pattern = r'1[3-9]\d{9}'
        phone_match = re.search(phone_pattern, text)
        phone = phone_match.group() if phone_match else ""
        if phone:
            confidence += 0.2
        
        # 提取收件人（常见模式：联系xxx，xxx师傅，姓名）
        recipient = ""
        recipient_patterns = [
            r'联系(.{2,4})',
            r'(.{2,4})师傅',
            r'收件人[：:]\s*(.{2,4})',
        ]
        for pattern in recipient_patterns:
            match = re.search(pattern, text)
            if match:
                recipient = match.group(1)
                confidence += 0.1
                break
        
        # 提取地址
        address = ""
        address_patterns = [
            r'([^，。！？,\.!\?]+(?:路|街|道|区|镇|村|号|室|楼|层)[^，。！？,\.!\?]*)',
            r'到达(.+?)(?:，|。|$)',
        ]
        for pattern in address_patterns:
            match = re.search(pattern, text)
            if match:
                address = match.group(1).strip()
                confidence += 0.1
                break
        
        if confidence >= 0.3:
            return ExpressInfo(
                raw_text=text,
                tracking_number=tracking_number,
                courier_company=courier_company,
                recipient=recipient,
                phone=phone,
                address=address,
                status="待收货"
            ), confidence
        
        return None, 0.0
    
    def _recognize_database(self, text: str) -> Tuple[Optional[DatabaseInfo], float]:
        """识别数据库账号信息"""
        confidence = 0.0
        text_lower = text.lower()
        
        # 检测数据库关键词
        db_type = ""
        for keyword in self.DATABASE_KEYWORDS:
            if keyword in text_lower:
                db_type = keyword.upper()
                if keyword in ["mysql", "postgresql", "mongodb", "redis"]:
                    confidence += 0.4
                else:
                    confidence += 0.2
                break
        
        # 提取主机地址
        host = ""
        host_patterns = [
            r'(?:host|主机|地址|host:|ip:?)\s*[：:]?\s*([0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3})',
            r'(?:host|主机|地址)\s*[：:]?\s*([\w\.-]+)',
            r'@([0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3})',
        ]
        for pattern in host_patterns:
            match = re.search(pattern, text_lower)
            if match:
                host = match.group(1)
                confidence += 0.2
                break
        
        # 提取端口
        port = ""
        port_patterns = [
            r'(?:port|端口)[：:]?\s*(\d{2,5})',
            r':(\d{4,5})(?:\s|,|;|$)',
        ]
        for pattern in port_patterns:
            match = re.search(pattern, text_lower)
            if match:
                port = match.group(1)
                confidence += 0.1
                break
        
        # 提取用户名
        username = ""
        username_patterns = [
            r'(?:user|username|用户名|账号|账户)[：:]?\s*(\w+)',
            r'(?:账号|用户)[：:]?\s*(\w+)',
        ]
        for pattern in username_patterns:
            match = re.search(pattern, text_lower)
            if match:
                username = match.group(1)
                confidence += 0.15
                break
        
        # 提取密码
        password = ""
        password_patterns = [
            r'(?:password|密码|pwd)[：:]?\s*([^\s,，;；]+)',
            r'密码[：:]?\s*([^\s,，;；]+)',
        ]
        for pattern in password_patterns:
            match = re.search(pattern, text_lower)
            if match:
                password = match.group(1)
                confidence += 0.15
                break
        
        # 提取数据库名
        database_name = ""
        db_name_patterns = [
            r'(?:database|数据库名|db)[：:]?\s*(\w+)',
        ]
        for pattern in db_name_patterns:
            match = re.search(pattern, text_lower)
            if match:
                database_name = match.group(1)
                confidence += 0.1
                break
        
        if confidence >= 0.4:
            return DatabaseInfo(
                raw_text=text,
                db_type=db_type,
                host=host,
                port=port,
                username=username,
                password=password,
                database_name=database_name
            ), confidence
        
        return None, 0.0
    
    def _recognize_id_card(self, text: str) -> Tuple[Optional[IDCardInfo], float]:
        """识别身份证信息"""
        confidence = 0.0
        
        # 身份证号码格式：18位数字，最后一位可能是X
        id_pattern = r'[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx]'
        id_match = re.search(id_pattern, text)
        
        if not id_match:
            return None, 0.0
        
        id_number = id_match.group()
        confidence = 0.9
        
        # 从身份证号提取信息
        birth_date = f"{id_number[6:10]}-{id_number[10:12]}-{id_number[12:14]}"
        gender_code = int(id_number[16])
        gender = "男" if gender_code % 2 == 1 else "女"
        
        # 尝试提取姓名
        name = ""
        name_patterns = [
            r'姓名[：:]?\s*([^\s]{2,4})',
            r'([^\s]{2,4})\s*' + id_number,
        ]
        for pattern in name_patterns:
            match = re.search(pattern, text)
            if match:
                name = match.group(1)
                break
        
        # 尝试提取地址
        address = ""
        address_patterns = [
            r'(?:地址|住址)[：:]?\s*([^，。]+)',
        ]
        for pattern in address_patterns:
            match = re.search(pattern, text)
            if match:
                address = match.group(1)
                break
        
        return IDCardInfo(
            raw_text=text,
            id_number=id_number,
            name=name,
            gender=gender,
            birth_date=birth_date,
            address=address
        ), confidence
    
    def _recognize_bank_card(self, text: str) -> Tuple[Optional[BankCardInfo], float]:
        """识别银行卡信息"""
        confidence = 0.0
        
        # 银行卡号：13-19位数字
        card_pattern = r'\b\d{13,19}\b'
        card_match = re.search(card_pattern, text)
        
        if not card_match:
            return None, 0.0
        
        card_number = card_match.group()
        
        # 检查是否有银行关键词
        bank_keywords = ["银行", "bank", "工商", "建设", "农业", "中国", "招商", "交通", "浦发", "民生", "兴业"]
        bank_name = ""
        for keyword in bank_keywords:
            if keyword in text:
                bank_name = keyword
                confidence += 0.3
                break
        
        # 如果有卡号但没有银行关键词，置信度较低
        if not bank_name:
            confidence = 0.2
        else:
            confidence = 0.6
        
        # 提取持卡人
        card_holder = ""
        holder_patterns = [
            r'(?:持卡人|姓名)[：:]?\s*([^\s]{2,4})',
        ]
        for pattern in holder_patterns:
            match = re.search(pattern, text)
            if match:
                card_holder = match.group(1)
                confidence += 0.1
                break
        
        # 提取有效期
        expiry_date = ""
        expiry_patterns = [
            r'(?:有效期|到期)[：:]?\s*(\d{2}/\d{2})',
            r'(\d{2}/\d{2})',
        ]
        for pattern in expiry_patterns:
            match = re.search(pattern, text)
            if match:
                expiry_date = match.group(1)
                confidence += 0.1
                break
        
        # 提取CVV
        cvv = ""
        cvv_patterns = [
            r'(?:cvv|安全码)[：:]?\s*(\d{3})',
        ]
        for pattern in cvv_patterns:
            match = re.search(pattern, text.lower())
            if match:
                cvv = match.group(1)
                confidence += 0.1
                break
        
        if confidence >= 0.3:
            return BankCardInfo(
                raw_text=text,
                card_number=card_number,
                bank_name=bank_name,
                card_holder=card_holder,
                expiry_date=expiry_date,
                cvv=cvv
            ), confidence
        
        return None, 0.0
    
    def _recognize_wifi(self, text: str) -> Tuple[Optional[WiFiInfo], float]:
        """识别WiFi信息"""
        confidence = 0.0
        text_lower = text.lower()
        
        # 检测WiFi关键词
        wifi_keywords = ["wifi", "wi-fi", "无线", "ssid"]
        has_wifi_keyword = any(keyword in text_lower for keyword in wifi_keywords)
        
        if not has_wifi_keyword:
            return None, 0.0
        
        confidence = 0.3
        
        # 提取SSID
        ssid = ""
        ssid_patterns = [
            r'(?:ssid|网络名|名称)[：:]?\s*([^\s,，;；]+)',
            r'wifi[：:]?\s*([^\s,，;；]+)',
        ]
        for pattern in ssid_patterns:
            match = re.search(pattern, text_lower)
            if match:
                ssid = match.group(1)
                confidence += 0.3
                break
        
        # 提取密码
        password = ""
        password_patterns = [
            r'(?:password|密码|pwd|pass)[：:]?\s*([^\s,，;；]+)',
            r'密码[：:]?\s*([^\s,，;；]+)',
        ]
        for pattern in password_patterns:
            match = re.search(pattern, text_lower)
            if match:
                password = match.group(1)
                confidence += 0.3
                break
        
        # 提取加密类型
        security_type = ""
        security_keywords = ["wpa", "wpa2", "wpa3", "wep"]
        for keyword in security_keywords:
            if keyword in text_lower:
                security_type = keyword.upper()
                confidence += 0.1
                break
        
        if confidence >= 0.5:
            return WiFiInfo(
                raw_text=text,
                ssid=ssid,
                password=password,
                security_type=security_type,
                location=""
            ), confidence
        
        return None, 0.0
    
    def _recognize_social_account(self, text: str) -> Tuple[Optional[SocialAccountInfo], float]:
        """识别社交账号信息"""
        confidence = 0.0
        text_lower = text.lower()
        
        # 检测社交平台关键词
        platform = ""
        for platform_name in self.SOCIAL_PLATFORMS:
            if platform_name in text_lower:
                platform = platform_name
                confidence = 0.4
                break
        
        if not platform:
            return None, 0.0
        
        # 提取用户名/账号
        username = ""
        username_patterns = [
            r'(?:账号|用户名|username|account)[：:]?\s*([^\s,，;；]+)',
        ]
        for pattern in username_patterns:
            match = re.search(pattern, text_lower)
            if match:
                username = match.group(1)
                confidence += 0.2
                break
        
        # 提取密码
        password = ""
        password_patterns = [
            r'(?:password|密码|pwd)[：:]?\s*([^\s,，;；]+)',
        ]
        for pattern in password_patterns:
            match = re.search(pattern, text_lower)
            if match:
                password = match.group(1)
                confidence += 0.2
                break
        
        # 提取邮箱
        email = ""
        email_pattern = r'[\w\.-]+@[\w\.-]+\.\w+'
        email_match = re.search(email_pattern, text)
        if email_match:
            email = email_match.group()
            confidence += 0.1
        
        # 提取电话
        phone = ""
        phone_pattern = r'1[3-9]\d{9}'
        phone_match = re.search(phone_pattern, text)
        if phone_match:
            phone = phone_match.group()
            confidence += 0.1
        
        if confidence >= 0.5:
            return SocialAccountInfo(
                raw_text=text,
                platform=platform,
                username=username,
                password=password,
                email=email,
                phone=phone
            ), confidence
        
        return None, 0.0
    
    def _recognize_website_account(self, text: str) -> Tuple[Optional[WebsiteAccountInfo], float]:
        """识别网站账号信息"""
        confidence = 0.0
        
        # 检测URL
        url_pattern = r'https?://[^\s]+'
        url_match = re.search(url_pattern, text)
        
        if not url_match:
            return None, 0.0
        
        url = url_match.group()
        confidence = 0.4
        
        # 提取网站名称
        website = ""
        domain_match = re.search(r'://(?:www\.)?([^/]+)', url)
        if domain_match:
            website = domain_match.group(1)
        
        # 提取用户名
        username = ""
        username_patterns = [
            r'(?:账号|用户名|username|user)[：:]?\s*([^\s,，;；]+)',
        ]
        for pattern in username_patterns:
            match = re.search(pattern, text.lower())
            if match:
                username = match.group(1)
                confidence += 0.2
                break
        
        # 提取密码
        password = ""
        password_patterns = [
            r'(?:password|密码|pwd)[：:]?\s*([^\s,，;；]+)',
        ]
        for pattern in password_patterns:
            match = re.search(pattern, text.lower())
            if match:
                password = match.group(1)
                confidence += 0.2
                break
        
        # 提取邮箱
        email = ""
        email_pattern = r'[\w\.-]+@[\w\.-]+\.\w+'
        email_match = re.search(email_pattern, text)
        if email_match:
            email = email_match.group()
            confidence += 0.1
        
        if confidence >= 0.5:
            return WebsiteAccountInfo(
                raw_text=text,
                website=website,
                url=url,
                username=username,
                password=password,
                email=email
            ), confidence
        
        return None, 0.0
