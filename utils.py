"""
工具函数模块
"""

import hashlib
from datetime import datetime
from typing import Any, Dict


def hash_password(password: str) -> str:
    """对密码进行哈希"""
    return hashlib.sha256(password.encode()).hexdigest()


def get_current_time() -> str:
    """获取当前时间的ISO格式字符串"""
    return datetime.now().isoformat()


def format_datetime(iso_string: str) -> str:
    """格式化ISO时间字符串为可读格式"""
    try:
        dt = datetime.fromisoformat(iso_string)
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except:
        return iso_string


def mask_sensitive_data(data: str, show_chars: int = 4) -> str:
    """
    遮蔽敏感数据
    :param data: 原始数据
    :param show_chars: 显示的字符数
    :return: 遮蔽后的数据
    """
    if not data or len(data) <= show_chars:
        return data
    
    return '*' * (len(data) - show_chars) + data[-show_chars:]


def truncate_text(text: str, max_length: int = 50) -> str:
    """
    截断文本
    :param text: 原始文本
    :param max_length: 最大长度
    :return: 截断后的文本
    """
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."


def validate_phone(phone: str) -> bool:
    """验证手机号格式"""
    import re
    pattern = r'^1[3-9]\d{9}$'
    return bool(re.match(pattern, phone))


def validate_email(email: str) -> bool:
    """验证邮箱格式"""
    import re
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return bool(re.match(pattern, email))


def validate_id_card(id_card: str) -> bool:
    """验证身份证号格式"""
    import re
    pattern = r'^[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx]$'
    return bool(re.match(pattern, id_card))


def copy_to_clipboard(text: str) -> bool:
    """
    复制文本到剪贴板
    :param text: 要复制的文本
    :return: 是否成功
    """
    try:
        import tkinter as tk
        root = tk.Tk()
        root.withdraw()
        root.clipboard_clear()
        root.clipboard_append(text)
        root.update()
        root.destroy()
        return True
    except Exception as e:
        print(f"复制失败: {e}")
        return False


def get_clipboard_text() -> str:
    """
    获取剪贴板文本
    :return: 剪贴板内容
    """
    try:
        import tkinter as tk
        root = tk.Tk()
        root.withdraw()
        text = root.clipboard_get()
        root.destroy()
        return text
    except Exception as e:
        print(f"获取剪贴板失败: {e}")
        return ""
