"""
配置管理模块
"""
import os
from pathlib import Path

# 应用信息
APP_NAME = "智能敏感信息管理器"
APP_VERSION = "1.0.0"
ORGANIZATION = "SmartInfoManager"

# 路径配置
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "data.db"

# 确保数据目录存在
DATA_DIR.mkdir(exist_ok=True)

# 信息类型定义
INFO_TYPES = {
    "express": "快递信息",
    "database": "数据库账号",
    "card": "银行卡信息",
    "account": "网站账号"
}

# 快递公司列表
EXPRESS_COMPANIES = [
    "顺丰速运", "顺丰", "SF Express",
    "中通快递", "中通", "ZTO Express",
    "圆通速递", "圆通", "YTO Express",
    "申通快递", "申通", "STO Express",
    "韵达快递", "韵达", "Yunda Express",
    "百世快递", "百世", "Best Express",
    "京东物流", "京东", "JD Logistics",
    "邮政EMS", "EMS", "China Post",
    "德邦快递", "德邦", "Deppon",
    "极兔速递", "极兔", "J&T Express"
]

# 数据库类型
DATABASE_TYPES = [
    "MySQL", "PostgreSQL", "MongoDB", "Redis", 
    "Oracle", "SQL Server", "SQLite", "MariaDB"
]

# 银行列表
BANKS = [
    "工商银行", "建设银行", "农业银行", "中国银行",
    "交通银行", "招商银行", "浦发银行", "兴业银行",
    "民生银行", "光大银行", "中信银行", "平安银行",
    "邮储银行", "华夏银行", "广发银行", "浙商银行"
]

# UI 配置
WINDOW_TITLE = APP_NAME
WINDOW_MIN_WIDTH = 1000
WINDOW_MIN_HEIGHT = 700

# 安全配置
AUTO_LOCK_TIMEOUT = 300  # 5分钟自动锁定（秒）
PASSWORD_MIN_LENGTH = 6

# 样式配置
STYLE_SHEET = """
QMainWindow {
    background-color: #f5f5f5;
}

QLabel {
    color: #333;
}

QPushButton {
    background-color: #4CAF50;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-size: 14px;
}

QPushButton:hover {
    background-color: #45a049;
}

QPushButton:pressed {
    background-color: #3d8b40;
}

QPushButton:disabled {
    background-color: #cccccc;
}

QPushButton#dangerButton {
    background-color: #f44336;
}

QPushButton#dangerButton:hover {
    background-color: #da190b;
}

QPushButton#secondaryButton {
    background-color: #2196F3;
}

QPushButton#secondaryButton:hover {
    background-color: #0b7dda;
}

QLineEdit, QTextEdit, QComboBox {
    padding: 8px;
    border: 1px solid #ddd;
    border-radius: 4px;
    background-color: white;
    font-size: 14px;
}

QLineEdit:focus, QTextEdit:focus {
    border: 2px solid #4CAF50;
}

QLineEdit[echoMode="2"] {
    lineedit-password-character: 42;
}

QListWidget {
    border: 1px solid #ddd;
    border-radius: 4px;
    background-color: white;
}

QListWidget::item {
    padding: 10px;
    border-bottom: 1px solid #eee;
}

QListWidget::item:selected {
    background-color: #4CAF50;
    color: white;
}

QListWidget::item:hover {
    background-color: #e8f5e9;
}

QGroupBox {
    border: 2px solid #ddd;
    border-radius: 6px;
    margin-top: 10px;
    font-weight: bold;
    padding-top: 10px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px;
}

QTabWidget::pane {
    border: 1px solid #ddd;
    border-radius: 4px;
}

QTabBar::tab {
    background-color: #e0e0e0;
    padding: 8px 16px;
    margin-right: 2px;
}

QTabBar::tab:selected {
    background-color: #4CAF50;
    color: white;
}

QToolBar {
    background-color: white;
    border-bottom: 1px solid #ddd;
    spacing: 5px;
    padding: 5px;
}

QStatusBar {
    background-color: white;
    border-top: 1px solid #ddd;
}

QScrollBar:vertical {
    border: none;
    background-color: #f5f5f5;
    width: 10px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background-color: #bdbdbd;
    border-radius: 5px;
    min-height: 20px;
}

QScrollBar::handle:vertical:hover {
    background-color: #9e9e9e;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
"""
