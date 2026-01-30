"""
智能敏感信息管理器 - 应用入口
"""
import sys
from PyQt5.QtWidgets import QApplication
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    
    # 设置应用信息
    app.setApplicationName("智能敏感信息管理器")
    app.setOrganizationName("SmartInfoManager")
    
    # 创建并显示主窗口
    window = MainWindow()
    window.show()
    
    # 运行应用
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
