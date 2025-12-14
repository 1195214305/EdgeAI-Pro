"""
EdgeAI Pro - 核心模型引擎
支持多种后端：OpenVINO、Ollama、Transformers、OpenAI兼容API

集成功能：
- 性能监控：自动记录推理延迟、token数等指标
"""
import os
import sys
import time
import uuid
import base64
from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any, Generator, Union
from pathlib import Path
from PIL import Image
import io

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import MODEL_CONFIG, GENERATION_CONFIG

# 性能监控（延迟导入避免循环依赖）
_performance_monitor = None
_monitor_enabled = True


def _get_monitor():
    """获取性能监控器（延迟初始化）"""
    global _performance_monitor
    if _performance_monitor is None and _monitor_enabled:
        try:
            from core.advanced.performance_monitor import get_monitor, InferenceMetrics
            _performance_monitor = get_monitor()
        except Exception:
            pass
    return _performance_monitor


def _record_inference(request_id: str, start_time: float, end_time: float,
                      input_text: str, output_text: str, model_name: str,
                      device: str = "", quantization: str = ""):
    """记录推理性能指标"""
    monitor = _get_monitor()
    if monitor is None:
        return

    try:
        from core.advanced.performance_monitor import InferenceMetrics

        # 估算 token 数（简单按字符估算，中文约1.5字符/token）
        input_tokens = len(input_text) // 2
        output_tokens = len(output_text) // 2

        total_latency = (end_time - start_time) * 1000  # 转为毫秒
        tokens_per_second = output_tokens / max(0.001, end_time - start_time)

        metrics = InferenceMetrics(
            request_id=request_id,
            timestamp=start_time,
            total_latency_ms=total_latency,
            first_token_latency_ms=total_latency * 0.3,  # 估算
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            tokens_per_second=tokens_per_second,
            model_name=model_name,
            device=device,
            quantization=quantization
        )
        monitor.record_inference(metrics)
    except Exception:
        pass


class BaseModelEngine(ABC):
    """模型引擎基类"""

    @abstractmethod
    def generate(self, prompt: str, image: Optional[Image.Image] = None,
                 system_prompt: str = None, **kwargs) -> str:
        """生成文本响应"""
        pass

    @abstractmethod
    def generate_stream(self, prompt: str, image: Optional[Image.Image] = None,
                        system_prompt: str = None, **kwargs) -> Generator[str, None, None]:
        """流式生成文本"""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """检查模型是否可用"""
        pass


class OllamaEngine(BaseModelEngine):
    """Ollama 本地模型引擎"""

    def __init__(self, config: dict = None):
        self.config = config or MODEL_CONFIG.get("ollama", {})
        self.base_url = self.config.get("base_url", "http://localhost:11434")
        self.model = self.config.get("model", "qwen2.5:7b")
        self.vision_model = self.config.get("vision_model", "llava:7b")
        self._client = None

    @property
    def client(self):
        if self._client is None:
            try:
                import ollama
                self._client = ollama.Client(host=self.base_url)
            except ImportError:
                raise ImportError("请安装 ollama: pip install ollama")
        return self._client

    def is_available(self) -> bool:
        """检查 Ollama 服务是否可用"""
        try:
            self.client.list()
            return True
        except Exception:
            return False

    def _image_to_base64(self, image: Image.Image) -> str:
        """将图像转换为 base64"""
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        return base64.b64encode(buffer.getvalue()).decode()

    def generate(self, prompt: str, image: Optional[Image.Image] = None,
                 system_prompt: str = None, **kwargs) -> str:
        """生成响应"""
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        # 构建用户消息
        if image is not None:
            # 使用视觉模型
            model = self.vision_model
            img_base64 = self._image_to_base64(image)
            messages.append({
                "role": "user",
                "content": prompt,
                "images": [img_base64]
            })
        else:
            model = self.model
            messages.append({"role": "user", "content": prompt})

        # 调用模型
        response = self.client.chat(
            model=model,
            messages=messages,
            options={
                "temperature": kwargs.get("temperature", GENERATION_CONFIG["temperature"]),
                "top_p": kwargs.get("top_p", GENERATION_CONFIG["top_p"]),
                "num_predict": kwargs.get("max_tokens", GENERATION_CONFIG["max_new_tokens"]),
            }
        )

        return response["message"]["content"]

    def generate_stream(self, prompt: str, image: Optional[Image.Image] = None,
                        system_prompt: str = None, **kwargs) -> Generator[str, None, None]:
        """流式生成"""
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        if image is not None:
            model = self.vision_model
            img_base64 = self._image_to_base64(image)
            messages.append({
                "role": "user",
                "content": prompt,
                "images": [img_base64]
            })
        else:
            model = self.model
            messages.append({"role": "user", "content": prompt})

        stream = self.client.chat(
            model=model,
            messages=messages,
            stream=True,
            options={
                "temperature": kwargs.get("temperature", GENERATION_CONFIG["temperature"]),
                "top_p": kwargs.get("top_p", GENERATION_CONFIG["top_p"]),
                "num_predict": kwargs.get("max_tokens", GENERATION_CONFIG["max_new_tokens"]),
            }
        )

        for chunk in stream:
            if "message" in chunk and "content" in chunk["message"]:
                yield chunk["message"]["content"]


class OpenVINOEngine(BaseModelEngine):
    """
    OpenVINO 本地推理引擎（推荐用于 Intel AI PC / 开发者云）

    说明：
    - 支持 LLM（纯文本）与 VLM（图文多模态）两种任务模式
    - 通过 `config/settings.py -> MODEL_CONFIG["openvino"]` 配置模型与设备
    - 依赖：`openvino` + `optimum-intel[openvino]` + `transformers`
    """

    def __init__(self, config: dict = None):
        self.config = config or MODEL_CONFIG.get("openvino", {})
        self.model_id = self.config.get("model_id")
        self.processor_id = self.config.get("processor_id")
        self.device = self.config.get("device", "AUTO")
        self.task = self.config.get("task", "vlm")  # "llm" / "vlm"

        self._model = None
        self._tokenizer = None
        self._processor = None

    def is_available(self) -> bool:
        try:
            import openvino  # noqa: F401
            import optimum.intel.openvino  # noqa: F401
            import transformers  # noqa: F401
            return True
        except Exception:
            return False

    def _load(self):
        """懒加载 OpenVINO 模型与 tokenizer/processor。"""
        if self._model is not None:
            return

        if not self.model_id:
            raise ValueError("OpenVINOEngine 缺少 model_id 配置（MODEL_CONFIG['openvino']['model_id']）")
        if not self.processor_id:
            raise ValueError("OpenVINOEngine 缺少 processor_id 配置（MODEL_CONFIG['openvino']['processor_id']）")

        import torch
        from transformers import AutoTokenizer, AutoProcessor
        from optimum.intel.openvino import OVModelForCausalLM

        if self.task == "vlm":
            # VLM：优先加载可视化 CausalLM；若不可用则降级为文本 LLM。
            try:
                from optimum.intel.openvino import OVModelForVisualCausalLM  # type: ignore
                self._model = OVModelForVisualCausalLM.from_pretrained(
                    self.model_id,
                    device=self.device,
                    trust_remote_code=True,
                )
                self._processor = AutoProcessor.from_pretrained(self.processor_id, trust_remote_code=True)
            except Exception:
                self._model = OVModelForCausalLM.from_pretrained(
                    self.model_id,
                    device=self.device,
                    trust_remote_code=True,
                )
                self._tokenizer = AutoTokenizer.from_pretrained(self.processor_id, trust_remote_code=True)
        else:
            self._model = OVModelForCausalLM.from_pretrained(
                self.model_id,
                device=self.device,
                trust_remote_code=True,
            )
            self._tokenizer = AutoTokenizer.from_pretrained(self.processor_id, trust_remote_code=True)

        # OpenVINO 模型不需要显式 .to(device)，但这里保持 torch 相关接口一致性。
        self._torch = torch

    def _build_messages(self, prompt: str, system_prompt: str = None,
                        image: Optional[Image.Image] = None) -> List[Dict[str, Any]]:
        messages: List[Dict[str, Any]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        if image is None:
            messages.append({"role": "user", "content": prompt})
            return messages

        messages.append({
            "role": "user",
            "content": [
                {"type": "image", "image": image},
                {"type": "text", "text": prompt},
            ]
        })
        return messages

    def generate(self, prompt: str, image: Optional[Image.Image] = None,
                 system_prompt: str = None, **kwargs) -> str:
        self._load()

        max_new_tokens = kwargs.get("max_tokens", GENERATION_CONFIG["max_new_tokens"])
        temperature = kwargs.get("temperature", GENERATION_CONFIG["temperature"])
        top_p = kwargs.get("top_p", GENERATION_CONFIG["top_p"])

        messages = self._build_messages(prompt, system_prompt=system_prompt, image=image)

        # VLM（图文）
        if image is not None and self._processor is not None:
            text = self._processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            inputs = self._processor(text=[text], images=[image], return_tensors="pt")

            generated_ids = self._model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                top_p=top_p,
                do_sample=True,
            )

            input_len = inputs["input_ids"].shape[1]
            generated_ids = generated_ids[:, input_len:]
            return self._processor.batch_decode(generated_ids, skip_special_tokens=True)[0].strip()

        # LLM（纯文本）
        tokenizer = self._tokenizer
        if tokenizer is None and self._processor is not None and hasattr(self._processor, "tokenizer"):
            tokenizer = self._processor.tokenizer

        if tokenizer is None:
            raise RuntimeError("OpenVINOEngine 未能初始化 tokenizer/processor（请检查 processor_id 与依赖）。")

        text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = tokenizer(text, return_tensors="pt")

        generated_ids = self._model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_p=top_p,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id,
        )

        generated_ids = generated_ids[:, inputs["input_ids"].shape[1]:]
        return tokenizer.decode(generated_ids[0], skip_special_tokens=True).strip()

    def generate_stream(self, prompt: str, image: Optional[Image.Image] = None,
                        system_prompt: str = None, **kwargs) -> Generator[str, None, None]:
        # OpenVINO 的流式实现需要额外的 token 回调；MVP 先返回整段输出。
        yield self.generate(prompt, image=image, system_prompt=system_prompt, **kwargs)


class TransformersEngine(BaseModelEngine):
    """Transformers 本地模型引擎 (使用 GPU)"""

    def __init__(self, config: dict = None):
        self.config = config or MODEL_CONFIG.get("transformers", {})
        self.model_name = self.config.get("model_name", "Qwen/Qwen2.5-7B-Instruct")
        self.vision_model_name = self.config.get("vision_model", "Qwen/Qwen2-VL-7B-Instruct")
        self.device = self.config.get("device", "cuda")
        self.load_in_4bit = self.config.get("load_in_4bit", True)
        self.load_in_8bit = self.config.get("load_in_8bit", False)

        self._model = None
        self._tokenizer = None
        self._vision_model = None
        self._vision_processor = None

    def _load_model(self):
        """懒加载模型"""
        if self._model is not None:
            return

        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

            # 量化配置
            quantization_config = None
            if self.load_in_4bit:
                quantization_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_compute_dtype=torch.float16,
                    bnb_4bit_quant_type="nf4",
                    bnb_4bit_use_double_quant=True,
                )
            elif self.load_in_8bit:
                quantization_config = BitsAndBytesConfig(load_in_8bit=True)

            # 加载模型
            self._tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                trust_remote_code=True
            )

            self._model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                device_map="auto",
                quantization_config=quantization_config,
                trust_remote_code=True,
                torch_dtype=torch.float16,
            )

        except ImportError as e:
            raise ImportError(f"请安装依赖: {e}")

    def is_available(self) -> bool:
        """检查是否可用"""
        try:
            import torch
            return torch.cuda.is_available() or self.device == "cpu"
        except ImportError:
            return False

    def generate(self, prompt: str, image: Optional[Image.Image] = None,
                 system_prompt: str = None, **kwargs) -> str:
        """生成响应"""
        self._load_model()

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        # 使用 chat template
        text = self._tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True
        )

        inputs = self._tokenizer(text, return_tensors="pt").to(self._model.device)

        outputs = self._model.generate(
            **inputs,
            max_new_tokens=kwargs.get("max_tokens", GENERATION_CONFIG["max_new_tokens"]),
            temperature=kwargs.get("temperature", GENERATION_CONFIG["temperature"]),
            top_p=kwargs.get("top_p", GENERATION_CONFIG["top_p"]),
            do_sample=True,
            pad_token_id=self._tokenizer.pad_token_id,
        )

        response = self._tokenizer.decode(outputs[0][inputs.input_ids.shape[1]:], skip_special_tokens=True)
        return response

    def generate_stream(self, prompt: str, image: Optional[Image.Image] = None,
                        system_prompt: str = None, **kwargs) -> Generator[str, None, None]:
        """流式生成 (Transformers 需要 TextIteratorStreamer)"""
        # 简化实现：直接返回完整响应
        response = self.generate(prompt, image, system_prompt, **kwargs)
        yield response


class OpenAICompatibleEngine(BaseModelEngine):
    """OpenAI 兼容 API 引擎 (vLLM, LocalAI 等)"""

    def __init__(self, config: dict = None):
        self.config = config or MODEL_CONFIG.get("openai_compatible", {})
        self.base_url = self.config.get("base_url", "http://localhost:8000/v1")
        self.api_key = self.config.get("api_key", "not-needed")
        self.model = self.config.get("model", "qwen2.5-7b")
        self._client = None

    @property
    def client(self):
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(
                    base_url=self.base_url,
                    api_key=self.api_key
                )
            except ImportError:
                raise ImportError("请安装 openai: pip install openai")
        return self._client

    def is_available(self) -> bool:
        """检查服务是否可用"""
        try:
            self.client.models.list()
            return True
        except Exception:
            return False

    def generate(self, prompt: str, image: Optional[Image.Image] = None,
                 system_prompt: str = None, **kwargs) -> str:
        """生成响应"""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=kwargs.get("max_tokens", GENERATION_CONFIG["max_new_tokens"]),
            temperature=kwargs.get("temperature", GENERATION_CONFIG["temperature"]),
            top_p=kwargs.get("top_p", GENERATION_CONFIG["top_p"]),
        )

        return response.choices[0].message.content

    def generate_stream(self, prompt: str, image: Optional[Image.Image] = None,
                        system_prompt: str = None, **kwargs) -> Generator[str, None, None]:
        """流式生成"""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        stream = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=kwargs.get("max_tokens", GENERATION_CONFIG["max_new_tokens"]),
            temperature=kwargs.get("temperature", GENERATION_CONFIG["temperature"]),
            top_p=kwargs.get("top_p", GENERATION_CONFIG["top_p"]),
            stream=True,
        )

        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content


class ModelEngine:
    """统一模型引擎接口（集成性能监控）"""

    def __init__(self, provider: str = None):
        """
        初始化模型引擎

        Args:
            provider: 模型提供者，可选 "ollama", "transformers", "openai_compatible", "openvino"
        """
        self.provider = provider or MODEL_CONFIG.get("provider", "ollama")
        self._engine = None
        self._model_name = ""
        self._device = ""
        self._quantization = ""
        self._init_engine()

    def _init_engine(self):
        """初始化对应的引擎"""
        if self.provider == "openvino":
            self._engine = OpenVINOEngine()
            config = MODEL_CONFIG.get("openvino", {})
            self._model_name = config.get("model_id", "OpenVINO-Model")
            self._device = config.get("device", "AUTO")
            self._quantization = "INT4"  # OpenVINO 通常使用 INT4
        elif self.provider == "ollama":
            self._engine = OllamaEngine()
            config = MODEL_CONFIG.get("ollama", {})
            self._model_name = config.get("model", "ollama-model")
            self._device = "CPU/GPU"
        elif self.provider == "transformers":
            self._engine = TransformersEngine()
            config = MODEL_CONFIG.get("transformers", {})
            self._model_name = config.get("model_name", "transformers-model")
            self._device = config.get("device", "cuda")
            self._quantization = "INT4" if config.get("load_in_4bit") else ("INT8" if config.get("load_in_8bit") else "FP16")
        elif self.provider == "openai_compatible":
            self._engine = OpenAICompatibleEngine()
            config = MODEL_CONFIG.get("openai_compatible", {})
            self._model_name = config.get("model", "api-model")
            self._device = "API"
        else:
            raise ValueError(f"不支持的模型提供者: {self.provider}")

    def is_available(self) -> bool:
        """检查模型是否可用"""
        return self._engine.is_available()

    def generate(self, prompt: str, image: Optional[Image.Image] = None,
                 system_prompt: str = None, **kwargs) -> str:
        """生成响应（自动记录性能指标）"""
        request_id = str(uuid.uuid4())[:8]
        start_time = time.time()

        # 调用实际的生成方法
        response = self._engine.generate(prompt, image, system_prompt, **kwargs)

        end_time = time.time()

        # 记录性能指标
        _record_inference(
            request_id=request_id,
            start_time=start_time,
            end_time=end_time,
            input_text=prompt,
            output_text=response,
            model_name=self._model_name,
            device=self._device,
            quantization=self._quantization
        )

        return response

    def generate_stream(self, prompt: str, image: Optional[Image.Image] = None,
                        system_prompt: str = None, **kwargs) -> Generator[str, None, None]:
        """流式生成（自动记录性能指标）"""
        request_id = str(uuid.uuid4())[:8]
        start_time = time.time()
        full_response = []

        for chunk in self._engine.generate_stream(prompt, image, system_prompt, **kwargs):
            full_response.append(chunk)
            yield chunk

        end_time = time.time()

        # 记录性能指标
        _record_inference(
            request_id=request_id,
            start_time=start_time,
            end_time=end_time,
            input_text=prompt,
            output_text="".join(full_response),
            model_name=self._model_name,
            device=self._device,
            quantization=self._quantization
        )

    def chat(self, messages: List[Dict[str, str]], image: Optional[Image.Image] = None,
             **kwargs) -> str:
        """多轮对话"""
        # 构建完整的对话历史
        full_prompt = ""
        system_prompt = None

        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")

            if role == "system":
                system_prompt = content
            elif role == "user":
                full_prompt += f"用户: {content}\n"
            elif role == "assistant":
                full_prompt += f"助手: {content}\n"

        full_prompt += "助手: "

        return self.generate(full_prompt, image, system_prompt, **kwargs)


# 全局模型引擎实例
_global_engine: Optional[ModelEngine] = None


def get_engine(provider: str = None) -> ModelEngine:
    """获取模型引擎实例"""
    global _global_engine
    if _global_engine is None or (provider and _global_engine.provider != provider):
        _global_engine = ModelEngine(provider)
    return _global_engine


def generate(prompt: str, image: Optional[Image.Image] = None,
             system_prompt: str = None, **kwargs) -> str:
    """便捷的生成函数"""
    engine = get_engine()
    return engine.generate(prompt, image, system_prompt, **kwargs)


def generate_stream(prompt: str, image: Optional[Image.Image] = None,
                    system_prompt: str = None, **kwargs) -> Generator[str, None, None]:
    """便捷的流式生成函数"""
    engine = get_engine()
    return engine.generate_stream(prompt, image, system_prompt, **kwargs)


if __name__ == "__main__":
    # 测试代码
    print("测试模型引擎...")

    engine = get_engine("ollama")

    if engine.is_available():
        print("模型服务可用")
        response = engine.generate("你好，请介绍一下你自己。")
        print(f"响应: {response}")
    else:
        print("模型服务不可用，请确保 Ollama 已启动")
