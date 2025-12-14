# 🏔️ EdgeAI Pro - 端侧全能智能助手

<p align="center">
  <img src="assets/images/backgrounds/main_bg.png" alt="EdgeAI Pro" width="600">
</p>

<p align="center">
  <b>120个AI超能力 · 完全离线运行 · 新中式水墨风格</b>
</p>

<p align="center">
  <a href="#功能特性">功能特性</a> •
  <a href="#快速开始">快速开始</a> •
  <a href="#技术架构">技术架构</a> •
  <a href="#创新亮点">创新亮点</a>
</p>

---

## 🎯 项目简介

**EdgeAI Pro** 是一款基于 **Qwen2-VL-7B** + **OpenVINO** 的端侧全能 AI 助手，完全离线运行，数据不出设备！

### 核心优势

| 特性 | 说明 |
|------|------|
| 🔒 **隐私安全** | 100% 本地运行，数据永不上传 |
| ⚡ **极致优化** | OpenVINO + INT4 量化 + NPU 加速 |
| 🎨 **精美界面** | 独创新中式水墨风格设计 |
| 🧠 **智能记忆** | 跨会话记忆，越用越懂你 |
| 🤖 **Agent 编排** | 120+ 功能智能调度 |

---

## ✨ 功能特性

### 8 大功能板块 · 120 项智能能力

- 📜 **智能文档处理** (15项) - PDF解析、OCR识别、文档生成
- 🧮 **智能办公助手** (18项) - 邮件撰写、会议纪要、数据分析
- 📚 **智能学习助手** (15项) - 答疑解惑、知识点讲解、错题分析
- ✍️ **智能创作中心** (16项) - 文章写作、文案创作、剧本创作
- 🍵 **智能生活助手** (14项) - 健康管理、饮食规划、出行计划
- 🔏 **专业行业应用** (18项) - 法律、金融、医疗、教育
- 🪞 **图像视觉处理** (12项) - 多模态理解、图表解读
- 💬 **聊天智慧问答** (12项) - 知识问答、多轮对话

---

## 🚀 快速开始

### 环境要求

- **处理器**: Intel Core Ultra Series (含 NPU)
- **内存**: 16GB+ RAM (推荐 32GB)
- **系统**: Windows 11
- **Python**: 3.10+

### 一键部署

```bash
# 1. 克隆项目
git clone https://github.com/YourUsername/EdgeAI-Pro.git
cd EdgeAI-Pro

# 2. Windows 一键部署
deploy_windows.bat

# 3. 启动应用
start.bat

# 4. 打开浏览器访问
# http://localhost:7888
```

### 手动安装

```bash
# 安装依赖
pip install -r requirements.txt

# 下载模型 (首次运行)
python download_model.py

# 启动应用
python app.py
```

---

## 🏗️ 技术架构

```
┌─────────────────────────────────────────────────────────┐
│                    EdgeAI Pro 架构                       │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │
│  │  呈现层      │  │  核心引擎    │  │  数据层     │      │
│  │ Gradio UI   │  │ Qwen2-VL    │  │ ChromaDB   │      │
│  │ 水墨主题    │  │ Agent编排   │  │ 知识图谱    │      │
│  └─────────────┘  └─────────────┘  └─────────────┘      │
│                         │                                │
│  ┌─────────────────────────────────────────────────┐    │
│  │               OpenVINO 优化层                     │    │
│  │  INT4量化 · NPU加速 · 模型热切换 · 性能监控      │    │
│  └─────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

### 技术栈

- **模型**: Qwen2-VL-7B-Instruct (INT4-OpenVINO)
- **推理**: OpenVINO 2024.0 + Optimum-Intel
- **前端**: Gradio 4.0 + 自定义水墨主题
- **向量库**: ChromaDB
- **语言**: Python 3.10+

---

## 💡 创新亮点

### 1. 🤖 AI Agent 任务编排
自动拆解复杂任务，智能调度 120+ 功能模块，实现"一句话办多件事"

### 2. 📊 性能监控与热切换
实时监控 CPU/GPU/NPU 使用情况，支持模型热切换，无需重启应用

### 3. 🧠 增量学习引擎
基于用户反馈持续优化，学习个人偏好，越用越懂你

### 4. 💾 多模态记忆系统
三层记忆架构 + 智能遗忘机制，跨会话记住重要信息

---

## 📁 项目结构

```
EdgeAI-Pro/
├── app.py                 # 应用入口
├── deploy_windows.bat     # Windows 一键部署
├── start.bat              # 启动脚本
├── requirements.txt       # 依赖清单
├── config/                # 配置文件
├── core/                  # 核心引擎
│   └── advanced/          # 四大创新模块
├── modules/               # 120个功能模块
├── ui/                    # 界面组件
├── api/                   # REST API
└── assets/                # 静态资源
```

---

## 🏆 比赛信息

本项目参加 **通义端侧 AI 创新挑战赛 - 赛道二：英特尔 AI PC**

- **魔搭社区**: [EdgeAI-Pro](https://modelscope.cn/studios/Ct201314/EdgeAI-Pro)

---

## 📄 开源协议

本项目采用 [MIT License](LICENSE) 开源协议。

---

## 🙏 致谢

- [通义千问](https://qwen.aliyun.com/) - Qwen2-VL 模型
- [OpenVINO](https://github.com/openvinotoolkit/openvino) - 端侧推理优化
- [Gradio](https://gradio.app/) - Web UI 框架
- [魔搭社区](https://modelscope.cn/) - 模型托管平台

---

<p align="center">
  ⭐ 如果这个项目对你有帮助，请给个 Star 支持一下！
</p>
