@echo off
REM 启动脚本 - Windows

echo 正在启动智能敏感信息管理器...

REM 检查Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到Python。请先安装Python 3.7+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM 显示Python版本
python --version

REM 检查是否安装了cryptography
python -c "import cryptography" >nul 2>&1
if %errorlevel% equ 0 (
    echo √ 已安装cryptography库（增强加密）
) else (
    echo ⚠ 未安装cryptography库，将使用标准库加密
    echo   可选：运行 'pip install cryptography' 获得更强的加密功能
)

REM 运行程序
python main.py

if %errorlevel% neq 0 (
    echo.
    echo 程序运行出错
    pause
)

exit /b 0
