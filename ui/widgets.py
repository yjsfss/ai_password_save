"""
自定义控件
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QGroupBox, QFormLayout
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QClipboard
from PyQt5.QtWidgets import QApplication


class FieldWidget(QWidget):
    """字段显示控件（支持复制）"""
    
    def __init__(self, label: str, value: str = "", is_secret: bool = False, parent=None):
        super().__init__(parent)
        self.is_secret = is_secret
        self.value = value
        self._init_ui(label)
    
    def _init_ui(self, label: str):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 5, 0, 5)
        
        # 标签
        label_widget = QLabel(label + ":")
        label_widget.setMinimumWidth(100)
        label_widget.setStyleSheet("font-weight: bold;")
        layout.addWidget(label_widget)
        
        # 值显示
        if self.is_secret:
            self.value_widget = QLineEdit()
            self.value_widget.setText(self.value)
            self.value_widget.setEchoMode(QLineEdit.Password)
            self.value_widget.setReadOnly(True)
        else:
            self.value_widget = QLineEdit()
            self.value_widget.setText(self.value)
            self.value_widget.setReadOnly(True)
        
        layout.addWidget(self.value_widget)
        
        # 复制按钮
        copy_btn = QPushButton("复制")
        copy_btn.setMaximumWidth(60)
        copy_btn.clicked.connect(self._copy_to_clipboard)
        layout.addWidget(copy_btn)
        
        # 显示/隐藏按钮（仅密码字段）
        if self.is_secret:
            self.toggle_btn = QPushButton("显示")
            self.toggle_btn.setMaximumWidth(60)
            self.toggle_btn.clicked.connect(self._toggle_visibility)
            layout.addWidget(self.toggle_btn)
    
    def _copy_to_clipboard(self):
        """复制到剪贴板"""
        clipboard = QApplication.clipboard()
        clipboard.setText(self.value)
    
    def _toggle_visibility(self):
        """切换显示/隐藏"""
        if self.value_widget.echoMode() == QLineEdit.Password:
            self.value_widget.setEchoMode(QLineEdit.Normal)
            self.toggle_btn.setText("隐藏")
        else:
            self.value_widget.setEchoMode(QLineEdit.Password)
            self.toggle_btn.setText("显示")
    
    def set_value(self, value: str):
        """设置值"""
        self.value = value
        self.value_widget.setText(value)


class InfoDetailWidget(QWidget):
    """信息详情显示控件"""
    
    edit_requested = pyqtSignal(int)
    delete_requested = pyqtSignal(int)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_item = None
        self._init_ui()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        # 标题
        self.title_label = QLabel("选择一个项目查看详情")
        self.title_label.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        layout.addWidget(self.title_label)
        
        # 详情容器
        self.detail_container = QWidget()
        self.detail_layout = QVBoxLayout(self.detail_container)
        layout.addWidget(self.detail_container)
        
        # 按钮区
        button_layout = QHBoxLayout()
        
        self.edit_btn = QPushButton("编辑")
        self.edit_btn.setObjectName("secondaryButton")
        self.edit_btn.clicked.connect(self._on_edit)
        self.edit_btn.setEnabled(False)
        button_layout.addWidget(self.edit_btn)
        
        self.delete_btn = QPushButton("删除")
        self.delete_btn.setObjectName("dangerButton")
        self.delete_btn.clicked.connect(self._on_delete)
        self.delete_btn.setEnabled(False)
        button_layout.addWidget(self.delete_btn)
        
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        layout.addStretch()
    
    def display_item(self, item):
        """显示项目详情"""
        self.current_item = item
        
        # 清空旧内容
        while self.detail_layout.count():
            child = self.detail_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # 设置标题
        self.title_label.setText(item.get_display_text())
        
        # 基本信息组
        basic_group = QGroupBox("基本信息")
        basic_layout = QVBoxLayout()
        
        basic_layout.addWidget(FieldWidget("标题", item.title))
        basic_layout.addWidget(FieldWidget("类型", item.info_type))
        if item.tags:
            basic_layout.addWidget(FieldWidget("标签", item.tags))
        
        basic_group.setLayout(basic_layout)
        self.detail_layout.addWidget(basic_group)
        
        # 详细信息组
        detail_group = QGroupBox("详细信息")
        detail_layout = QVBoxLayout()
        
        # 根据类型显示不同字段
        if item.info_type == "express":
            self._display_express_fields(detail_layout, item.data)
        elif item.info_type == "database":
            self._display_database_fields(detail_layout, item.data)
        elif item.info_type == "card":
            self._display_card_fields(detail_layout, item.data)
        elif item.info_type == "account":
            self._display_account_fields(detail_layout, item.data)
        
        detail_group.setLayout(detail_layout)
        self.detail_layout.addWidget(detail_group)
        
        # 备注
        if item.notes:
            notes_group = QGroupBox("备注")
            notes_layout = QVBoxLayout()
            notes_label = QLabel(item.notes)
            notes_label.setWordWrap(True)
            notes_layout.addWidget(notes_label)
            notes_group.setLayout(notes_layout)
            self.detail_layout.addWidget(notes_group)
        
        # 启用按钮
        self.edit_btn.setEnabled(True)
        self.delete_btn.setEnabled(True)
    
    def _display_express_fields(self, layout, data):
        """显示快递信息字段"""
        if 'company' in data:
            layout.addWidget(FieldWidget("快递公司", data['company']))
        if 'number' in data:
            layout.addWidget(FieldWidget("快递单号", data['number']))
        if 'address' in data:
            layout.addWidget(FieldWidget("地址", data['address']))
        if 'contact' in data:
            layout.addWidget(FieldWidget("联系人", data['contact']))
        if 'phone' in data:
            layout.addWidget(FieldWidget("电话", data['phone']))
    
    def _display_database_fields(self, layout, data):
        """显示数据库信息字段"""
        if 'db_type' in data:
            layout.addWidget(FieldWidget("数据库类型", data['db_type']))
        if 'host' in data:
            layout.addWidget(FieldWidget("主机地址", data['host']))
        if 'port' in data:
            layout.addWidget(FieldWidget("端口", data['port']))
        if 'database' in data:
            layout.addWidget(FieldWidget("数据库名", data['database']))
        if 'username' in data:
            layout.addWidget(FieldWidget("用户名", data['username']))
        if 'password' in data:
            layout.addWidget(FieldWidget("密码", data['password'], is_secret=True))
    
    def _display_card_fields(self, layout, data):
        """显示银行卡信息字段"""
        if 'bank' in data:
            layout.addWidget(FieldWidget("银行", data['bank']))
        if 'card_number' in data:
            layout.addWidget(FieldWidget("卡号", data['card_number'], is_secret=True))
        if 'cardholder' in data:
            layout.addWidget(FieldWidget("持卡人", data['cardholder']))
        if 'expiry' in data:
            layout.addWidget(FieldWidget("有效期", data['expiry']))
        if 'cvv' in data:
            layout.addWidget(FieldWidget("CVV", data['cvv'], is_secret=True))
    
    def _display_account_fields(self, layout, data):
        """显示账号信息字段"""
        if 'website' in data:
            layout.addWidget(FieldWidget("网站", data['website']))
        if 'url' in data:
            layout.addWidget(FieldWidget("URL", data['url']))
        if 'email' in data:
            layout.addWidget(FieldWidget("邮箱", data['email']))
        if 'username' in data:
            layout.addWidget(FieldWidget("用户名", data['username']))
        if 'password' in data:
            layout.addWidget(FieldWidget("密码", data['password'], is_secret=True))
    
    def clear(self):
        """清空显示"""
        self.current_item = None
        self.title_label.setText("选择一个项目查看详情")
        
        while self.detail_layout.count():
            child = self.detail_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        self.edit_btn.setEnabled(False)
        self.delete_btn.setEnabled(False)
    
    def _on_edit(self):
        """编辑按钮点击"""
        if self.current_item:
            self.edit_requested.emit(self.current_item.id)
    
    def _on_delete(self):
        """删除按钮点击"""
        if self.current_item:
            self.delete_requested.emit(self.current_item.id)
