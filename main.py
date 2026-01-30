#!/usr/bin/env python3
"""
智能敏感信息管理器 - 主程序入口
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from gui import run_app


def main():
    """主函数"""
    # 确保数据目录存在
    Config.ensure_data_dir()
    
    # 运行应用
    try:
        run_app()
    except KeyboardInterrupt:
        print("\n程序已退出")
        sys.exit(0)
    except Exception as e:
        print(f"程序运行错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
