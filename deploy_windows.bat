@echo off
chcp 65001 >nul
title EdgeAI Pro - Windows 一键部署脚本

echo ╔══════════════════════════════════════════════════════════════╗
echo ║           EdgeAI Pro - Intel 云机一键部署脚本                 ║
echo ║        适用于 Intel Core Ultra 处理器 + Windows 11           ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

:: 检查 Python
echo [1/6] 检查 Python 环境...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未找到 Python，请先安装 Python 3.10+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)
python --version
echo.

:: 创建虚拟环境
echo [2/6] 创建虚拟环境...
if not exist "venv" (
    python -m venv venv
    echo 虚拟环境创建成功
) else (
    echo 虚拟环境已存在，跳过创建
)
echo.

:: 激活虚拟环境
echo [3/6] 激活虚拟环境...
call venv\Scripts\activate.bat
echo.

:: 升级 pip
echo [4/6] 升级 pip...
python -m pip install --upgrade pip -q
echo.

:: 安装依赖
echo [5/6] 安装项目依赖（这可能需要几分钟）...
pip install -r requirements.txt -q
if %errorlevel% neq 0 (
    echo [警告] 部分依赖安装失败，尝试单独安装核心依赖...
    pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu -q
    pip install openvino optimum-intel transformers gradio Pillow -q
)

:: 安装 OpenVINO NPU 支持
echo 安装 OpenVINO NPU 支持...
pip install openvino-npu -q 2>nul
pip install openvino optimum-intel[openvino] --upgrade -q
echo.

:: 创建环境配置文件
echo [6/6] 创建环境配置文件...
(
echo # EdgeAI Pro 环境配置 - Intel Core Ultra + Windows 11
echo # 自动生成于 %date% %time%
echo.
echo # 使用 OpenVINO 后端（推荐）
echo EDGEAI_PROVIDER=openvino
echo.
echo # Qwen2-VL 多模态模型（INT4量化，适合端侧）
echo EDGEAI_OV_MODEL_ID=OpenVINO/Qwen2-VL-7B-Instruct-int4-ov
echo EDGEAI_OV_PROCESSOR_ID=Qwen/Qwen2-VL-7B-Instruct
echo.
echo # 设备选择：NPU 优先，自动回退到 GPU/CPU
echo EDGEAI_OV_DEVICE=AUTO
echo.
echo # 任务类型：vlm=多模态（图文）, llm=纯文本
echo EDGEAI_OV_TASK=vlm
) > .env

echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                     部署完成！                               ║
echo ╠══════════════════════════════════════════════════════════════╣
echo ║  启动方式：                                                  ║
echo ║  1. 双击 start.bat 启动应用                                  ║
echo ║  2. 或在命令行运行: python app.py                            ║
echo ║                                                              ║
echo ║  访问地址: http://localhost:7888                             ║
echo ║                                                              ║
echo ║  首次启动会自动下载模型（约4GB），请耐心等待                   ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

pause
