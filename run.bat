@echo off
REM 智能敏感信息管理器启动脚本 (Windows)

echo 检查 Python...
python --version
if errorlevel 1 (
    echo Python 未安装或未添加到 PATH
    pause
    exit /b 1
)

echo 检查依赖...
python -c "import PyQt5" 2>nul
if errorlevel 1 (
    echo PyQt5 未安装，正在安装...
    pip install -r requirements.txt
)

echo 启动应用...
python main.py

pause
