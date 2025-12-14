#!/bin/bash
# =============================================================================
# EdgeAI Pro - Intel 云机器一键部署脚本
# 用法: chmod +x deploy.sh && ./deploy.sh
# =============================================================================

set -e  # 遇到错误立即退出

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}"
echo "╔═══════════════════════════════════════════════════════════╗"
echo "║       EdgeAI Pro - Intel 云机器一键部署脚本               ║"
echo "║       端侧 AI 创新挑战赛 - Qwen + OpenVINO                ║"
echo "╚═══════════════════════════════════════════════════════════╝"
echo -e "${NC}"

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( cd "$SCRIPT_DIR/.." && pwd )"
cd "$PROJECT_ROOT"

echo -e "${YELLOW}[1/7] 检查系统环境...${NC}"
# 检查 Python 版本
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}错误: 未找到 Python3，正在安装...${NC}"
    sudo apt update && sudo apt install -y python3 python3-pip python3-venv
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo -e "${GREEN}Python 版本: $PYTHON_VERSION${NC}"

echo -e "${YELLOW}[2/7] 安装系统依赖...${NC}"
sudo apt update
sudo apt install -y git wget curl libgl1-mesa-glx libglib2.0-0

echo -e "${YELLOW}[3/7] 创建 Python 虚拟环境...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}虚拟环境创建成功${NC}"
else
    echo -e "${GREEN}虚拟环境已存在${NC}"
fi

# 激活虚拟环境
source venv/bin/activate

echo -e "${YELLOW}[4/7] 安装 Python 依赖...${NC}"
pip install --upgrade pip

# 安装 OpenVINO 核心依赖
echo "安装 OpenVINO..."
pip install openvino>=2024.0.0

echo "安装 optimum-intel..."
pip install optimum-intel[openvino]

echo "安装 transformers..."
pip install transformers accelerate

echo "安装 Gradio 和其他依赖..."
pip install gradio pillow

echo "安装 ModelScope（用于下载模型）..."
pip install modelscope

# 安装项目 requirements
if [ -f "requirements.txt" ]; then
    echo "安装项目依赖..."
    pip install -r requirements.txt
fi

echo -e "${YELLOW}[5/7] 下载 Qwen 模型...${NC}"
echo -e "${BLUE}这一步可能需要 10-30 分钟，取决于网络速度${NC}"

# 创建模型目录
mkdir -p models

# 运行模型下载脚本
python scripts/download_model.py

echo -e "${YELLOW}[6/7] 配置环境变量...${NC}"
# 创建环境变量文件
cat > .env << EOF
# EdgeAI Pro 环境配置
EDGEAI_PROVIDER=openvino
EDGEAI_OV_MODEL_ID=${PROJECT_ROOT}/models/qwen2-vl-7b-ov
EDGEAI_OV_PROCESSOR_ID=Qwen/Qwen2-VL-7B-Instruct
EDGEAI_OV_DEVICE=AUTO
EDGEAI_OV_TASK=vlm
EOF

echo -e "${GREEN}环境配置已保存到 .env 文件${NC}"

echo -e "${YELLOW}[7/7] 验证安装...${NC}"
python scripts/test_model.py

echo ""
echo -e "${GREEN}"
echo "╔═══════════════════════════════════════════════════════════╗"
echo "║                    部署完成！                              ║"
echo "╠═══════════════════════════════════════════════════════════╣"
echo "║  启动命令:                                                 ║"
echo "║    source venv/bin/activate && python app.py              ║"
echo "║                                                           ║"
echo "║  访问地址:                                                 ║"
echo "║    http://你的云机器IP:7888                                ║"
echo "║                                                           ║"
echo "║  后台运行:                                                 ║"
echo "║    nohup python app.py > app.log 2>&1 &                   ║"
echo "╚═══════════════════════════════════════════════════════════╝"
echo -e "${NC}"

# 询问是否立即启动
read -p "是否立即启动应用？(y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${BLUE}启动 EdgeAI Pro...${NC}"
    python app.py
fi
