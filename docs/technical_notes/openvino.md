# OpenVINO 技术笔记

## 模型与设备
- 推荐：OpenVINO/Qwen2-VL-7B-Instruct-int4-ov（INT4 量化）；处理器：Qwen/Qwen2-VL-7B-Instruct。
- 设备优先级：NPU > GPU > CPU，无法指定时使用 AUTO。

## 环境变量（示例）
- EDGEAI_PROVIDER=openvino
- EDGEAI_OV_MODEL_ID=OpenVINO/Qwen2-VL-7B-Instruct-int4-ov
- EDGEAI_OV_PROCESSOR_ID=Qwen/Qwen2-VL-7B-Instruct
- EDGEAI_OV_DEVICE=AUTO|NPU|GPU|CPU

## 优化策略
- 量化：INT8/INT4 降低显存/内存占用，优先使用官方已量化权重。
- 图优化：算子融合、常量折叠（OpenVINO 默认图优化）。
- 动态 batch：根据输入长度/并发调整 batch size，避免显存溢出。
- 输入预处理：图像统一分辨率/色彩空间；PDF 首页转图像用于多模态；OCR 结果可复用。
- 缓存：模型与 tokenizer 缓存到本地 models/；向量库缓存到 data/cache/ 与 SQLite。

## 性能提示
- 大输入（长文/多图）时分片处理，降低峰值显存。
- 视觉推理尽量使用 NPU/GPU；文本生成可 AUTO 交由调度。
- 监控延迟与吞吐，必要时降低生成长度/温度或限制并发。

## 常见问题排查
- 模型未找到：确认 models/ 路径或 EDGEAI_OV_MODEL_ID 配置正确。
- 设备不支持：切换 EDGEAI_OV_DEVICE=AUTO/CPU 测试；检查驱动与 OpenVINO 版本。
- 内存不足：改用 INT4 模型，或在 config 中限制最大输入/生成长度。
