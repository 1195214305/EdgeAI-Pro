@echo off
chcp 65001 >nul
echo.
echo ╔═══════════════════════════════════════════════════════════╗
echo ║       EdgeAI Pro - Windows 本地部署脚本                   ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.

cd /d "%~dp0\.."

echo [1/4] 创建 Python 虚拟环境...
if not exist "venv" (
    python -m venv venv
    echo 虚拟环境创建成功
) else (
    echo 虚拟环境已存在
)

echo.
echo [2/4] 激活虚拟环境并安装依赖...
call venv\Scripts\activate.bat

pip install --upgrade pip
pip install openvino optimum-intel[openvino] transformers accelerate
pip install gradio pillow modelscope
pip install -r requirements.txt

echo.
echo [3/4] 下载模型...
python scripts\download_model.py

echo.
echo [4/4] 测试模型...
python scripts\test_model.py

echo.
echo ═══════════════════════════════════════════════════════════
echo   部署完成！
echo   启动命令: venv\Scripts\activate.bat ^&^& python app.py
echo ═══════════════════════════════════════════════════════════
echo.

set /p run="是否立即启动应用？(y/n) "
if /i "%run%"=="y" (
    python app.py
)

pause
