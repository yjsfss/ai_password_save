"""
添加/编辑对话框
"""
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QTextEdit, QComboBox, QPushButton,
    QGroupBox, QFormLayout, QApplication, QMessageBox
)
from PyQt5.QtCore import Qt
from core.models import InfoItem
import config


class AddDialog(QDialog):
    """添加/编辑信息对话框"""
    
    def __init__(self, controller, item: InfoItem = None, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.item = item
        self.is_edit_mode = item is not None
        
        self._init_ui()
        
        if self.is_edit_mode:
            self._load_item_data()
    
    def _init_ui(self):
        self.setWindowTitle("编辑信息" if self.is_edit_mode else "添加信息")
        self.setMinimumWidth(700)
        self.setMinimumHeight(600)
        
        layout = QVBoxLayout(self)
        
        # 智能粘贴区域（仅新建模式）
        if not self.is_edit_mode:
            paste_group = QGroupBox("智能识别（可选）")
            paste_layout = QVBoxLayout()
            
            paste_hint = QLabel("粘贴包含敏感信息的文本，系统将自动识别并填充字段：")
            paste_layout.addWidget(paste_hint)
            
            self.paste_text = QTextEdit()
            self.paste_text.setPlaceholderText("例如：【顺丰速运】亲，您的包裹SF123456已到达...")
            self.paste_text.setMaximumHeight(100)
            paste_layout.addWidget(self.paste_text)
            
            paste_btn = QPushButton("🔍 智能识别")
            paste_btn.setObjectName("secondaryButton")
            paste_btn.clicked.connect(self._recognize_text)
            paste_layout.addWidget(paste_btn)
            
            paste_group.setLayout(paste_layout)
            layout.addWidget(paste_group)
        
        # 基本信息
        basic_group = QGroupBox("基本信息")
        basic_layout = QFormLayout()
        
        self.type_combo = QComboBox()
        self.type_combo.addItems([
            "快递信息",
            "数据库账号",
            "银行卡信息",
            "网站账号"
        ])
        self.type_combo.currentIndexChanged.connect(self._on_type_changed)
        basic_layout.addRow("信息类型:", self.type_combo)
        
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("为这条信息起个名字")
        basic_layout.addRow("*标题:", self.title_input)
        
        self.tags_input = QLineEdit()
        self.tags_input.setPlaceholderText("用逗号分隔多个标签")
        basic_layout.addRow("标签:", self.tags_input)
        
        basic_group.setLayout(basic_layout)
        layout.addWidget(basic_group)
        
        # 详细信息（动态）
        self.detail_group = QGroupBox("详细信息")
        self.detail_layout = QFormLayout()
        self.detail_group.setLayout(self.detail_layout)
        layout.addWidget(self.detail_group)
        
        # 备注
        notes_group = QGroupBox("备注")
        notes_layout = QVBoxLayout()
        
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("添加备注信息...")
        self.notes_input.setMaximumHeight(100)
        notes_layout.addWidget(self.notes_input)
        
        notes_group.setLayout(notes_layout)
        layout.addWidget(notes_group)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton("保存")
        save_btn.clicked.connect(self._save)
        button_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("取消")
        cancel_btn.setObjectName("secondaryButton")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        
        # 初始显示
        self._on_type_changed(0)
    
    def _on_type_changed(self, index):
        """信息类型改变"""
        # 清空详细信息区域
        while self.detail_layout.rowCount() > 0:
            self.detail_layout.removeRow(0)
        
        self.field_widgets = {}
        
        type_map = {
            0: "express",
            1: "database",
            2: "card",
            3: "account"
        }
        
        info_type = type_map[index]
        
        if info_type == "express":
            self._create_express_fields()
        elif info_type == "database":
            self._create_database_fields()
        elif info_type == "card":
            self._create_card_fields()
        elif info_type == "account":
            self._create_account_fields()
    
    def _create_express_fields(self):
        """创建快递信息字段"""
        self.field_widgets['company'] = QComboBox()
        self.field_widgets['company'].setEditable(True)
        self.field_widgets['company'].addItems(config.EXPRESS_COMPANIES)
        self.detail_layout.addRow("快递公司:", self.field_widgets['company'])
        
        self.field_widgets['number'] = QLineEdit()
        self.detail_layout.addRow("*快递单号:", self.field_widgets['number'])
        
        self.field_widgets['address'] = QLineEdit()
        self.detail_layout.addRow("地址:", self.field_widgets['address'])
        
        self.field_widgets['contact'] = QLineEdit()
        self.detail_layout.addRow("联系人:", self.field_widgets['contact'])
        
        self.field_widgets['phone'] = QLineEdit()
        self.detail_layout.addRow("电话:", self.field_widgets['phone'])
    
    def _create_database_fields(self):
        """创建数据库账号字段"""
        self.field_widgets['db_type'] = QComboBox()
        self.field_widgets['db_type'].addItems(config.DATABASE_TYPES)
        self.detail_layout.addRow("数据库类型:", self.field_widgets['db_type'])
        
        self.field_widgets['host'] = QLineEdit()
        self.detail_layout.addRow("*主机地址:", self.field_widgets['host'])
        
        self.field_widgets['port'] = QLineEdit()
        self.detail_layout.addRow("端口:", self.field_widgets['port'])
        
        self.field_widgets['database'] = QLineEdit()
        self.detail_layout.addRow("数据库名:", self.field_widgets['database'])
        
        self.field_widgets['username'] = QLineEdit()
        self.detail_layout.addRow("*用户名:", self.field_widgets['username'])
        
        self.field_widgets['password'] = QLineEdit()
        self.field_widgets['password'].setEchoMode(QLineEdit.Password)
        self.detail_layout.addRow("*密码:", self.field_widgets['password'])
    
    def _create_card_fields(self):
        """创建银行卡信息字段"""
        self.field_widgets['bank'] = QComboBox()
        self.field_widgets['bank'].setEditable(True)
        self.field_widgets['bank'].addItems(config.BANKS)
        self.detail_layout.addRow("银行:", self.field_widgets['bank'])
        
        self.field_widgets['card_number'] = QLineEdit()
        self.detail_layout.addRow("*卡号:", self.field_widgets['card_number'])
        
        self.field_widgets['cardholder'] = QLineEdit()
        self.detail_layout.addRow("持卡人:", self.field_widgets['cardholder'])
        
        self.field_widgets['expiry'] = QLineEdit()
        self.field_widgets['expiry'].setPlaceholderText("MM/YY")
        self.detail_layout.addRow("有效期:", self.field_widgets['expiry'])
        
        self.field_widgets['cvv'] = QLineEdit()
        self.field_widgets['cvv'].setEchoMode(QLineEdit.Password)
        self.field_widgets['cvv'].setMaxLength(3)
        self.detail_layout.addRow("CVV:", self.field_widgets['cvv'])
    
    def _create_account_fields(self):
        """创建网站账号字段"""
        self.field_widgets['website'] = QLineEdit()
        self.detail_layout.addRow("*网站名称:", self.field_widgets['website'])
        
        self.field_widgets['url'] = QLineEdit()
        self.detail_layout.addRow("URL:", self.field_widgets['url'])
        
        self.field_widgets['email'] = QLineEdit()
        self.detail_layout.addRow("邮箱:", self.field_widgets['email'])
        
        self.field_widgets['username'] = QLineEdit()
        self.detail_layout.addRow("*用户名:", self.field_widgets['username'])
        
        self.field_widgets['password'] = QLineEdit()
        self.field_widgets['password'].setEchoMode(QLineEdit.Password)
        self.detail_layout.addRow("*密码:", self.field_widgets['password'])
    
    def _recognize_text(self):
        """智能识别文本"""
        text = self.paste_text.toPlainText().strip()
        
        if not text:
            QMessageBox.warning(self, "提示", "请先粘贴要识别的文本")
            return
        
        result = self.controller.recognize_text(text)
        
        if not result.is_valid():
            QMessageBox.information(self, "识别结果", "未能识别出有效信息，请手动填写")
            return
        
        # 设置信息类型
        type_map = {
            "express": 0,
            "database": 1,
            "card": 2,
            "account": 3
        }
        
        if result.info_type in type_map:
            self.type_combo.setCurrentIndex(type_map[result.info_type])
        
        # 填充字段
        for field, value in result.data.items():
            if field in self.field_widgets:
                widget = self.field_widgets[field]
                if isinstance(widget, QLineEdit):
                    widget.setText(str(value))
                elif isinstance(widget, QComboBox):
                    widget.setCurrentText(str(value))
        
        # 自动生成标题
        if not self.title_input.text():
            summary = self._generate_title(result.info_type, result.data)
            self.title_input.setText(summary)
        
        QMessageBox.information(
            self, 
            "识别成功", 
            f"已识别为：{config.INFO_TYPES.get(result.info_type)}\n置信度：{result.confidence:.0%}\n\n请检查并完善信息后保存"
        )
    
    def _generate_title(self, info_type: str, data: dict) -> str:
        """生成标题"""
        if info_type == "express":
            company = data.get('company', '快递')
            number = data.get('number', '')
            return f"{company} {number}"
        elif info_type == "database":
            db_type = data.get('db_type', '数据库')
            host = data.get('host', '')
            return f"{db_type} @ {host}"
        elif info_type == "card":
            bank = data.get('bank', '银行卡')
            return f"{bank}卡"
        elif info_type == "account":
            website = data.get('website', '账号')
            return f"{website}账号"
        return "未命名"
    
    def _load_item_data(self):
        """加载现有数据（编辑模式）"""
        if not self.item:
            return
        
        # 设置类型
        type_map = {
            "express": 0,
            "database": 1,
            "card": 2,
            "account": 3
        }
        
        if self.item.info_type in type_map:
            self.type_combo.setCurrentIndex(type_map[self.item.info_type])
        
        # 基本信息
        self.title_input.setText(self.item.title)
        self.tags_input.setText(self.item.tags)
        self.notes_input.setText(self.item.notes)
        
        # 详细信息
        for field, value in self.item.data.items():
            if field in self.field_widgets:
                widget = self.field_widgets[field]
                if isinstance(widget, QLineEdit):
                    widget.setText(str(value))
                elif isinstance(widget, QComboBox):
                    widget.setCurrentText(str(value))
    
    def _save(self):
        """保存"""
        # 验证必填字段
        title = self.title_input.text().strip()
        if not title:
            QMessageBox.warning(self, "验证失败", "请填写标题")
            return
        
        # 收集数据
        data = {}
        for field, widget in self.field_widgets.items():
            if isinstance(widget, QLineEdit):
                value = widget.text().strip()
                if value:
                    data[field] = value
            elif isinstance(widget, QComboBox):
                value = widget.currentText().strip()
                if value:
                    data[field] = value
        
        # 创建或更新 InfoItem
        if self.is_edit_mode:
            item = self.item
        else:
            item = InfoItem()
        
        type_map = {
            0: "express",
            1: "database",
            2: "card",
            3: "account"
        }
        
        item.info_type = type_map[self.type_combo.currentIndex()]
        item.title = title
        item.tags = self.tags_input.text().strip()
        item.notes = self.notes_input.toPlainText().strip()
        item.data = data
        
        # 保存到数据库
        try:
            if self.is_edit_mode:
                success = self.controller.update_item(item)
            else:
                item_id = self.controller.add_item(item)
                success = item_id is not None
            
            if success:
                self.accept()
            else:
                QMessageBox.critical(self, "错误", "保存失败，请重试")
        
        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存失败：{str(e)}")
