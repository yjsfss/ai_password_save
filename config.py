"""
配置管理模块
"""

import os
from pathlib import Path


class Config:
    """应用配置"""
    
    # 应用信息
    APP_NAME = "智能敏感信息管理器"
    APP_VERSION = "1.0.0"
    
    # 数据目录
    DATA_DIR = Path.home() / ".smart_info_manager"
    
    # 数据库路径
    DB_PATH = DATA_DIR / "data.db"
    
    # 配置文件路径
    CONFIG_FILE = DATA_DIR / "config.json"
    
    # 窗口配置
    WINDOW_WIDTH = 1000
    WINDOW_HEIGHT = 700
    WINDOW_MIN_WIDTH = 800
    WINDOW_MIN_HEIGHT = 600
    
    # 自动锁定时间（秒）
    AUTO_LOCK_TIMEOUT = 300  # 5分钟
    
    # 支持的信息类型
    INFO_TYPES = [
        "全部",
        "快递",
        "数据库",
        "银行卡",
        "信用卡",
        "身份证",
        "社交账号",
        "WiFi",
        "网站账号",
    ]
    
    # 颜色主题
    COLORS = {
        "primary": "#2196F3",
        "secondary": "#FFC107",
        "success": "#4CAF50",
        "danger": "#F44336",
        "warning": "#FF9800",
        "info": "#00BCD4",
        "light": "#F5F5F5",
        "dark": "#212121",
        "bg": "#FFFFFF",
        "fg": "#333333",
    }
    
    @classmethod
    def ensure_data_dir(cls):
        """确保数据目录存在"""
        cls.DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def get_db_path(cls) -> str:
        """获取数据库路径"""
        cls.ensure_data_dir()
        return str(cls.DB_PATH)
