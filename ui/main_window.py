"""
主窗口
"""
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QListWidget, QListWidgetItem, QPushButton, QLabel,
    QLineEdit, QComboBox, QToolBar, QStatusBar, QMessageBox,
    QSplitter, QInputDialog, QDialog
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QIcon
from ui.add_dialog import AddDialog
from ui.widgets import InfoDetailWidget
from core.controller import Controller
import config


class MainWindow(QMainWindow):
    """主窗口"""
    
    def __init__(self):
        super().__init__()
        self.controller = Controller()
        self.current_filter = None
        self.auto_lock_timer = None
        
        self._init_ui()
        self._check_first_run()
    
    def _init_ui(self):
        self.setWindowTitle(config.WINDOW_TITLE)
        self.setMinimumSize(config.WINDOW_MIN_WIDTH, config.WINDOW_MIN_HEIGHT)
        
        # 应用样式
        self.setStyleSheet(config.STYLE_SHEET)
        
        # 工具栏
        self._create_toolbar()
        
        # 中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        
        # 搜索和筛选区域
        filter_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 搜索...")
        self.search_input.textChanged.connect(self._on_search)
        filter_layout.addWidget(self.search_input)
        
        self.type_filter = QComboBox()
        self.type_filter.addItems(["全部", "快递信息", "数据库账号", "银行卡信息", "网站账号"])
        self.type_filter.currentIndexChanged.connect(self._on_filter_changed)
        self.type_filter.setMaximumWidth(150)
        filter_layout.addWidget(self.type_filter)
        
        main_layout.addLayout(filter_layout)
        
        # 分割器（列表和详情）
        splitter = QSplitter(Qt.Horizontal)
        
        # 左侧列表
        self.list_widget = QListWidget()
        self.list_widget.itemClicked.connect(self._on_item_clicked)
        splitter.addWidget(self.list_widget)
        
        # 右侧详情
        self.detail_widget = InfoDetailWidget()
        self.detail_widget.edit_requested.connect(self._edit_item)
        self.detail_widget.delete_requested.connect(self._delete_item)
        splitter.addWidget(self.detail_widget)
        
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        
        main_layout.addWidget(splitter)
        
        # 状态栏
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self._update_status()
    
    def _create_toolbar(self):
        """创建工具栏"""
        toolbar = QToolBar()
        self.addToolBar(toolbar)
        
        # 添加按钮
        add_btn = QPushButton("➕ 添加")
        add_btn.clicked.connect(self._add_item)
        toolbar.addWidget(add_btn)
        
        toolbar.addSeparator()
        
        # 刷新按钮
        refresh_btn = QPushButton("🔄 刷新")
        refresh_btn.setObjectName("secondaryButton")
        refresh_btn.clicked.connect(self._refresh_list)
        toolbar.addWidget(refresh_btn)
        
        toolbar.addSeparator()
        
        # 锁定按钮
        self.lock_btn = QPushButton("🔒 锁定")
        self.lock_btn.setObjectName("dangerButton")
        self.lock_btn.clicked.connect(self._lock)
        toolbar.addWidget(self.lock_btn)
        
        # 添加弹性空间
        spacer = QWidget()
        spacer.setSizePolicy(QWidget.Policy.Expanding, QWidget.Policy.Preferred)
        toolbar.addWidget(spacer)
        
        # 统计信息
        self.stats_label = QLabel()
        toolbar.addWidget(self.stats_label)
    
    def _check_first_run(self):
        """检查首次运行"""
        if self.controller.is_first_run():
            self._setup_password()
        else:
            self._unlock_dialog()
    
    def _setup_password(self):
        """设置主密码"""
        msg = QMessageBox(self)
        msg.setWindowTitle("欢迎使用")
        msg.setText(
            "首次使用需要设置主密码\n\n"
            "主密码用于加密所有敏感数据\n"
            "请妥善保管，忘记后无法找回！"
        )
        msg.setIcon(QMessageBox.Information)
        msg.setStandardButtons(QMessageBox.Ok)
        msg.exec_()
        
        while True:
            password, ok = QInputDialog.getText(
                self,
                "设置主密码",
                f"请输入主密码（至少{config.PASSWORD_MIN_LENGTH}位）：",
                QLineEdit.Password
            )
            
            if not ok:
                self.close()
                return
            
            if len(password) < config.PASSWORD_MIN_LENGTH:
                QMessageBox.warning(
                    self,
                    "密码太短",
                    f"密码至少需要{config.PASSWORD_MIN_LENGTH}位"
                )
                continue
            
            password2, ok = QInputDialog.getText(
                self,
                "确认密码",
                "请再次输入密码：",
                QLineEdit.Password
            )
            
            if not ok:
                self.close()
                return
            
            if password != password2:
                QMessageBox.warning(self, "密码不一致", "两次输入的密码不一致")
                continue
            
            if self.controller.setup_password(password):
                QMessageBox.information(self, "设置成功", "主密码设置成功！")
                self._start_auto_lock_timer()
                self._refresh_list()
                break
            else:
                QMessageBox.critical(self, "设置失败", "密码设置失败，请重试")
    
    def _unlock_dialog(self):
        """解锁对话框"""
        while True:
            password, ok = QInputDialog.getText(
                self,
                "解锁",
                "请输入主密码：",
                QLineEdit.Password
            )
            
            if not ok:
                self.close()
                return
            
            if self.controller.unlock(password):
                QMessageBox.information(self, "解锁成功", "欢迎回来！")
                self._start_auto_lock_timer()
                self._refresh_list()
                break
            else:
                QMessageBox.warning(self, "密码错误", "密码错误，请重试")
    
    def _start_auto_lock_timer(self):
        """启动自动锁定计时器"""
        if self.auto_lock_timer:
            self.auto_lock_timer.stop()
        
        self.auto_lock_timer = QTimer(self)
        self.auto_lock_timer.timeout.connect(self._auto_lock)
        self.auto_lock_timer.start(config.AUTO_LOCK_TIMEOUT * 1000)
    
    def _reset_auto_lock_timer(self):
        """重置自动锁定计时器"""
        if self.auto_lock_timer:
            self.auto_lock_timer.stop()
            self.auto_lock_timer.start(config.AUTO_LOCK_TIMEOUT * 1000)
    
    def _auto_lock(self):
        """自动锁定"""
        self._lock()
        QMessageBox.information(self, "自动锁定", "已自动锁定，请重新输入密码")
        self._unlock_dialog()
    
    def _lock(self):
        """锁定"""
        self.controller.lock()
        self.list_widget.clear()
        self.detail_widget.clear()
        
        if self.auto_lock_timer:
            self.auto_lock_timer.stop()
    
    def _add_item(self):
        """添加项目"""
        if self.controller.is_locked():
            QMessageBox.warning(self, "已锁定", "请先解锁")
            self._unlock_dialog()
            return
        
        self._reset_auto_lock_timer()
        
        dialog = AddDialog(self.controller, parent=self)
        if dialog.exec_() == QDialog.Accepted:
            self._refresh_list()
            QMessageBox.information(self, "成功", "添加成功！")
    
    def _edit_item(self, item_id: int):
        """编辑项目"""
        if self.controller.is_locked():
            QMessageBox.warning(self, "已锁定", "请先解锁")
            self._unlock_dialog()
            return
        
        self._reset_auto_lock_timer()
        
        item = self.controller.get_item(item_id)
        if not item:
            QMessageBox.warning(self, "错误", "项目不存在")
            return
        
        dialog = AddDialog(self.controller, item, parent=self)
        if dialog.exec_() == QDialog.Accepted:
            self._refresh_list()
            QMessageBox.information(self, "成功", "更新成功！")
    
    def _delete_item(self, item_id: int):
        """删除项目"""
        if self.controller.is_locked():
            QMessageBox.warning(self, "已锁定", "请先解锁")
            return
        
        self._reset_auto_lock_timer()
        
        reply = QMessageBox.question(
            self,
            "确认删除",
            "确定要删除这个项目吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            if self.controller.delete_item(item_id):
                self._refresh_list()
                self.detail_widget.clear()
                QMessageBox.information(self, "成功", "删除成功！")
            else:
                QMessageBox.critical(self, "错误", "删除失败")
    
    def _refresh_list(self):
        """刷新列表"""
        if self.controller.is_locked():
            return
        
        self._reset_auto_lock_timer()
        
        self.list_widget.clear()
        
        # 获取数据
        items = self.controller.get_all_items(self.current_filter)
        
        # 填充列表
        for item in items:
            list_item = QListWidgetItem(self.list_widget)
            list_item.setText(f"{item.get_display_text()}\n{item.get_summary()}")
            list_item.setData(Qt.UserRole, item)
        
        # 更新统计
        self._update_stats()
        self._update_status()
    
    def _on_item_clicked(self, list_item: QListWidgetItem):
        """列表项点击"""
        if self.controller.is_locked():
            return
        
        self._reset_auto_lock_timer()
        
        item = list_item.data(Qt.UserRole)
        self.detail_widget.display_item(item)
    
    def _on_search(self, text: str):
        """搜索"""
        if self.controller.is_locked():
            return
        
        self._reset_auto_lock_timer()
        
        if not text:
            self._refresh_list()
            return
        
        self.list_widget.clear()
        
        items = self.controller.search_items(text)
        
        for item in items:
            if self.current_filter and item.info_type != self.current_filter:
                continue
            
            list_item = QListWidgetItem(self.list_widget)
            list_item.setText(f"{item.get_display_text()}\n{item.get_summary()}")
            list_item.setData(Qt.UserRole, item)
    
    def _on_filter_changed(self, index: int):
        """筛选改变"""
        filter_map = {
            0: None,
            1: "express",
            2: "database",
            3: "card",
            4: "account"
        }
        
        self.current_filter = filter_map[index]
        self._refresh_list()
    
    def _update_stats(self):
        """更新统计信息"""
        if self.controller.is_locked():
            self.stats_label.setText("🔒 已锁定")
            return
        
        stats = self.controller.get_statistics()
        self.stats_label.setText(
            f"📊 总计: {stats['total']} | "
            f"📦 {stats['express']} | "
            f"💾 {stats['database']} | "
            f"💳 {stats['card']} | "
            f"🔐 {stats['account']}"
        )
    
    def _update_status(self):
        """更新状态栏"""
        if self.controller.is_locked():
            self.status_bar.showMessage("已锁定")
        else:
            self.status_bar.showMessage("就绪")
    
    def keyPressEvent(self, event):
        """键盘事件"""
        # Ctrl+F 聚焦搜索框
        if event.key() == Qt.Key_F and event.modifiers() == Qt.ControlModifier:
            self.search_input.setFocus()
            self.search_input.selectAll()
        # Ctrl+N 新建
        elif event.key() == Qt.Key_N and event.modifiers() == Qt.ControlModifier:
            self._add_item()
        # Ctrl+R 刷新
        elif event.key() == Qt.Key_R and event.modifiers() == Qt.ControlModifier:
            self._refresh_list()
        else:
            super().keyPressEvent(event)
