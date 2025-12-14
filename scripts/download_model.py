#!/usr/bin/env python3
"""
EdgeAI Pro - 模型下载脚本
支持从 ModelScope（魔搭）或 HuggingFace 下载 OpenVINO 优化的 Qwen 模型
"""

import os
import sys
import argparse
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
MODELS_DIR = PROJECT_ROOT / "models"

# 模型配置
MODELS = {
    "qwen2-vl-7b": {
        "modelscope_id": "OpenVINO/Qwen2-VL-7B-Instruct-int4-ov",
        "huggingface_id": "OpenVINO/Qwen2-VL-7B-Instruct-int4-ov",
        "local_name": "qwen2-vl-7b-ov",
        "description": "Qwen2-VL 7B 多模态模型 (推荐，支持图文)",
        "size": "~4GB",
    },
    "qwen2-vl-2b": {
        "modelscope_id": "OpenVINO/Qwen2-VL-2B-Instruct-int4-ov",
        "huggingface_id": "OpenVINO/Qwen2-VL-2B-Instruct-int4-ov",
        "local_name": "qwen2-vl-2b-ov",
        "description": "Qwen2-VL 2B 轻量多模态模型",
        "size": "~2GB",
    },
    "qwen2.5-7b": {
        "modelscope_id": "OpenVINO/Qwen2.5-7B-Instruct-int4-ov",
        "huggingface_id": "OpenVINO/Qwen2.5-7B-Instruct-int4-ov",
        "local_name": "qwen2.5-7b-ov",
        "description": "Qwen2.5 7B 纯文本模型",
        "size": "~4GB",
    },
    "qwen2.5-3b": {
        "modelscope_id": "OpenVINO/Qwen2.5-3B-Instruct-int4-ov",
        "huggingface_id": "OpenVINO/Qwen2.5-3B-Instruct-int4-ov",
        "local_name": "qwen2.5-3b-ov",
        "description": "Qwen2.5 3B 轻量纯文本模型",
        "size": "~2GB",
    },
}

DEFAULT_MODEL = "qwen2-vl-7b"


def download_from_modelscope(model_id: str, local_dir: Path) -> bool:
    """从 ModelScope 下载模型"""
    print(f"\n📦 从 ModelScope 下载: {model_id}")
    print(f"   目标目录: {local_dir}")

    try:
        from modelscope import snapshot_download

        snapshot_download(
            model_id=model_id,
            local_dir=str(local_dir),
            revision="master",
        )
        print(f"✅ 下载完成: {local_dir}")
        return True

    except ImportError:
        print("❌ 请先安装 modelscope: pip install modelscope")
        return False
    except Exception as e:
        print(f"❌ ModelScope 下载失败: {e}")
        return False


def download_from_huggingface(model_id: str, local_dir: Path) -> bool:
    """从 HuggingFace 下载模型"""
    print(f"\n📦 从 HuggingFace 下载: {model_id}")
    print(f"   目标目录: {local_dir}")

    try:
        from huggingface_hub import snapshot_download

        snapshot_download(
            repo_id=model_id,
            local_dir=str(local_dir),
            local_dir_use_symlinks=False,
        )
        print(f"✅ 下载完成: {local_dir}")
        return True

    except ImportError:
        print("❌ 请先安装 huggingface_hub: pip install huggingface_hub")
        return False
    except Exception as e:
        print(f"❌ HuggingFace 下载失败: {e}")
        return False


def download_model(model_key: str, source: str = "auto", force: bool = False) -> bool:
    """下载指定模型"""
    if model_key not in MODELS:
        print(f"❌ 未知模型: {model_key}")
        print(f"   可用模型: {', '.join(MODELS.keys())}")
        return False

    model_info = MODELS[model_key]
    local_dir = MODELS_DIR / model_info["local_name"]

    # 检查是否已存在
    if local_dir.exists() and not force:
        print(f"✅ 模型已存在: {local_dir}")
        print(f"   使用 --force 强制重新下载")
        return True

    # 创建目录
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    print(f"\n{'='*60}")
    print(f"模型: {model_info['description']}")
    print(f"大小: {model_info['size']}")
    print(f"{'='*60}")

    # 尝试下载
    if source == "modelscope" or source == "auto":
        if download_from_modelscope(model_info["modelscope_id"], local_dir):
            return True
        if source == "modelscope":
            return False

    if source == "huggingface" or source == "auto":
        if download_from_huggingface(model_info["huggingface_id"], local_dir):
            return True

    print("❌ 所有下载源均失败")
    return False


def update_config(model_key: str):
    """更新项目配置"""
    model_info = MODELS[model_key]
    local_dir = MODELS_DIR / model_info["local_name"]

    env_file = PROJECT_ROOT / ".env"

    # 确定 processor_id
    if "vl" in model_key.lower():
        processor_id = "Qwen/Qwen2-VL-7B-Instruct" if "7b" in model_key else "Qwen/Qwen2-VL-2B-Instruct"
        task = "vlm"
    else:
        processor_id = "Qwen/Qwen2.5-7B-Instruct" if "7b" in model_key else "Qwen/Qwen2.5-3B-Instruct"
        task = "llm"

    env_content = f"""# EdgeAI Pro 环境配置 (自动生成)
EDGEAI_PROVIDER=openvino
EDGEAI_OV_MODEL_ID={local_dir}
EDGEAI_OV_PROCESSOR_ID={processor_id}
EDGEAI_OV_DEVICE=AUTO
EDGEAI_OV_TASK={task}
"""

    with open(env_file, "w") as f:
        f.write(env_content)

    print(f"\n📝 配置已更新: {env_file}")


def list_models():
    """列出可用模型"""
    print("\n可用模型列表:")
    print("=" * 70)
    for key, info in MODELS.items():
        status = "✅ 已下载" if (MODELS_DIR / info["local_name"]).exists() else "⬜ 未下载"
        print(f"  {key:15} {info['size']:8} {status}")
        print(f"    └─ {info['description']}")
    print("=" * 70)
    print(f"\n默认模型: {DEFAULT_MODEL}")


def main():
    parser = argparse.ArgumentParser(
        description="EdgeAI Pro 模型下载工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python download_model.py                    # 下载默认模型 (qwen2-vl-7b)
  python download_model.py --model qwen2-vl-2b    # 下载轻量模型
  python download_model.py --source modelscope    # 指定从魔搭下载
  python download_model.py --list             # 列出可用模型
  python download_model.py --force            # 强制重新下载
        """
    )

    parser.add_argument(
        "--model", "-m",
        choices=list(MODELS.keys()),
        default=DEFAULT_MODEL,
        help=f"要下载的模型 (默认: {DEFAULT_MODEL})"
    )

    parser.add_argument(
        "--source", "-s",
        choices=["auto", "modelscope", "huggingface"],
        default="auto",
        help="下载源 (默认: auto，自动选择)"
    )

    parser.add_argument(
        "--force", "-f",
        action="store_true",
        help="强制重新下载（即使已存在）"
    )

    parser.add_argument(
        "--list", "-l",
        action="store_true",
        help="列出可用模型"
    )

    args = parser.parse_args()

    if args.list:
        list_models()
        return

    print("\n" + "=" * 60)
    print("     EdgeAI Pro - 模型下载工具")
    print("=" * 60)

    success = download_model(args.model, args.source, args.force)

    if success:
        update_config(args.model)
        print("\n" + "=" * 60)
        print("✅ 模型下载和配置完成！")
        print("=" * 60)
        print("\n下一步:")
        print("  1. 运行测试: python scripts/test_model.py")
        print("  2. 启动应用: python app.py")
    else:
        print("\n❌ 模型下载失败，请检查网络或手动下载")
        sys.exit(1)


if __name__ == "__main__":
    main()
