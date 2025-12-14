@echo off
chcp 65001 >nul
title EdgeAI Pro - 启动中...

echo ╔══════════════════════════════════════════════════════════════╗
echo ║                    EdgeAI Pro 启动器                          ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

:: 检查虚拟环境
if not exist "venv\Scripts\activate.bat" (
    echo [错误] 虚拟环境不存在，请先运行 deploy_windows.bat
    pause
    exit /b 1
)

:: 激活虚拟环境
echo [1/2] 激活虚拟环境...
call venv\Scripts\activate.bat
echo.

:: 启动应用
echo [2/2] 启动 EdgeAI Pro...
echo.
echo ════════════════════════════════════════════════════════════════
echo   应用启动后，请在浏览器访问: http://localhost:7888
echo   按 Ctrl+C 可停止应用
echo ════════════════════════════════════════════════════════════════
echo.

python app.py

:: 如果应用退出
echo.
echo 应用已停止
pause
