# 架构与技术栈

## 核心理念
- 一切计算本地化，隐私数据不出门；离线可用，默认不触网。
- 面向工作/学习/生活/创作全场景的 120 项功能，统一入口、统一模型调用。

## 流程图（Mermaid）
```mermaid
flowchart LR
    U[用户] --> UI[Gradio UI<br/>功能中心/聊天/知识库]
    UI --> FR[功能编排<br/>modules/feature_runner]
    FR --> MP[多模态预处理<br/>core/multimodal_processor]
    MP --> ME[模型引擎<br/>core/model_engine]
    ME --> OV[OpenVINO Runtime]
    OV --> DEV[NPU > GPU > CPU]
    ME -.RAG检索/写入.-> DATA[(SQLite/FAISS/JSON<br/>data/cache)]
    DATA -->|上下文| ME
    ME --> POST[后处理/导出<br/>utils/export_utils]
    POST --> UI
```

## 技术栈
- 模型：Qwen2-VL-7B-Instruct 多模态（文本+图像）。
- 推理：OpenVINO Runtime（异构加速 NPU/GPU/CPU，优先 NPU）。
- 前端：Gradio Web UI（可扩展桌面客户端/CLI）。
- 数据：SQLite（本地文档库）、FAISS（向量库）、JSON（配置/缓存）。
- 语言：Python 3.10+。

## 系统分层
- 用户界面层：Gradio Web UI（功能中心、聊天、知识库）；后续可扩展桌面端、CLI。
- 功能模块层：文档/办公/学习/创作/生活/行业/视觉/问答八大类 120 功能，统一功能编排。
- AI 引擎层：Qwen2-VL-7B-Instruct，多模态感知、文本生成、多轮对话；RAG 组合知识库。
- 加速优化层：OpenVINO Runtime，模型量化（INT8/INT4）、算子融合、动态 batch、设备优先级。
- 数据层：本地存储（SQLite/FAISS/JSON），模板与 Prompt（config/data），缓存（data/cache），模型权重（models/）。

## 目录与职责（落地到现有代码）
- app.py：应用入口，启动 Gradio。
- core/：模型引擎、会话管理、多模态预处理、知识库（RAG）、embedding 后端。
- modules/：8 大类功能入口（document/office/learning/creative/life/professional/vision/chat），feature_runner 统一执行。
- ui/：main_interface + pages（功能中心、聊天、知识库）；components 预留通用组件。
- utils/：文本、文件、导出、存储等通用工具。
- data/：templates、prompts、cache 等本地数据。
- models/：模型下载说明与权重存放位置。
- docs/：项目文档（本文件、features、roadmap、ui、technical notes）。
- tests/：最小化单测（不依赖真实大模型权重）。

## 数据与隐私
- 默认离线运行，所有推理在本地完成；敏感数据本地加密存储可选。
- 支持用户手动清理缓存/向量库；不上传文档至云端。
- 支持断网模式，避免外部依赖。

## 处理流程
输入（文本/图片/文档） → 预处理（core/multimodal_processor） → 功能拼装（modules/feature_runner） → 模型推理（core/model_engine + OpenVINO Runtime） → 后处理/导出（utils/export_utils） → UI 展示/文件导出。

## 性能与硬件要点
- 优先 NPU，其次 GPU，再次 CPU；根据设备可切 AUTO。
- 优先使用 INT8/INT4 量化模型，减小显存/内存占用。
- 动态 batch：根据并发与输入大小自适应 batch size。
- 视觉输入：PDF 可转首页图像用于多模态；截图/OCR 复用同一视觉管线。

## 常见问题排查（速查）
- 模型未找到：检查 models/ 路径或 EDGEAI_OV_MODEL_ID。
- 设备不支持：切换 EDGEAI_OV_DEVICE=AUTO/CPU 测试；检查驱动与 OpenVINO 版本。
- 内存不足：改用 INT4 模型，或在 config 中限制最大输入/生成长度。
