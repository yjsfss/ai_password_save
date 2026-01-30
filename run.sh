#!/bin/bash
# 启动脚本 - Linux/macOS

echo "正在启动智能敏感信息管理器..."

# 检查Python版本
if command -v python3 &> /dev/null; then
    PYTHON=python3
elif command -v python &> /dev/null; then
    PYTHON=python
else
    echo "错误: 未找到Python。请先安装Python 3.7+"
    exit 1
fi

# 获取Python版本
PYTHON_VERSION=$($PYTHON --version 2>&1 | awk '{print $2}')
echo "使用Python版本: $PYTHON_VERSION"

# 检查Python版本是否>=3.7
PYTHON_MAJOR=$($PYTHON -c 'import sys; print(sys.version_info.major)')
PYTHON_MINOR=$($PYTHON -c 'import sys; print(sys.version_info.minor)')

if [ $PYTHON_MAJOR -lt 3 ] || ([ $PYTHON_MAJOR -eq 3 ] && [ $PYTHON_MINOR -lt 7 ]); then
    echo "错误: 需要Python 3.7或更高版本，当前版本: $PYTHON_VERSION"
    exit 1
fi

# 检查是否安装了cryptography（可选）
if $PYTHON -c "import cryptography" 2>/dev/null; then
    echo "✓ 已安装cryptography库（增强加密）"
else
    echo "⚠ 未安装cryptography库，将使用标准库加密"
    echo "  可选：运行 'pip3 install cryptography' 获得更强的加密功能"
fi

# 运行程序
$PYTHON main.py

exit 0
