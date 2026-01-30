#!/bin/bash
# 智能敏感信息管理器启动脚本

# 检查 Python 版本
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python 版本: $python_version"

# 检查依赖
echo "检查依赖..."
if ! python3 -c "import PyQt5" 2>/dev/null; then
    echo "PyQt5 未安装，正在安装..."
    pip3 install -r requirements.txt
fi

# 启动应用
echo "启动应用..."
python3 main.py
