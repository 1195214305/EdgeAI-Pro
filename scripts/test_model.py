#!/usr/bin/env python3
"""
EdgeAI Pro - 模型测试脚本
验证模型是否正确安装和配置
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# 加载环境变量
env_file = PROJECT_ROOT / ".env"
if env_file.exists():
    with open(env_file) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ[key] = value


def test_openvino_installation():
    """测试 OpenVINO 是否正确安装"""
    print("\n[1/5] 检查 OpenVINO 安装...")
    try:
        import openvino
        print(f"  ✅ OpenVINO 版本: {openvino.__version__}")

        from openvino import Core
        core = Core()
        devices = core.available_devices
        print(f"  ✅ 可用设备: {devices}")
        return True
    except ImportError as e:
        print(f"  ❌ OpenVINO 未安装: {e}")
        return False


def test_optimum_intel():
    """测试 optimum-intel 是否正确安装"""
    print("\n[2/5] 检查 optimum-intel 安装...")
    try:
        import optimum.intel.openvino
        print("  ✅ optimum-intel[openvino] 已安装")
        return True
    except ImportError as e:
        print(f"  ❌ optimum-intel 未安装: {e}")
        return False


def test_transformers():
    """测试 transformers 是否正确安装"""
    print("\n[3/5] 检查 transformers 安装...")
    try:
        import transformers
        print(f"  ✅ transformers 版本: {transformers.__version__}")
        return True
    except ImportError as e:
        print(f"  ❌ transformers 未安装: {e}")
        return False


def test_model_files():
    """测试模型文件是否存在"""
    print("\n[4/5] 检查模型文件...")

    model_id = os.getenv("EDGEAI_OV_MODEL_ID", "")

    if not model_id:
        print("  ⚠️ 未配置 EDGEAI_OV_MODEL_ID 环境变量")
        print("     请运行: python scripts/download_model.py")
        return False

    model_path = Path(model_id)

    if not model_path.exists():
        print(f"  ❌ 模型目录不存在: {model_path}")
        print("     请运行: python scripts/download_model.py")
        return False

    # 检查关键文件
    required_files = ["openvino_model.xml", "openvino_model.bin"]
    missing = []

    for f in required_files:
        if not (model_path / f).exists():
            # 也检查子目录
            found = list(model_path.rglob(f))
            if not found:
                missing.append(f)

    if missing:
        print(f"  ⚠️ 缺少模型文件: {missing}")
        print("     模型可能下载不完整，请重新下载")
        return False

    print(f"  ✅ 模型目录: {model_path}")
    print(f"  ✅ 模型文件完整")
    return True


def test_model_loading():
    """测试模型是否能正确加载"""
    print("\n[5/5] 测试模型加载...")

    try:
        from core.model_engine import get_engine

        print("  正在初始化模型引擎...")
        engine = get_engine("openvino")

        if engine.is_available():
            print("  ✅ 模型引擎可用")
        else:
            print("  ❌ 模型引擎不可用")
            return False

        print("  正在进行简单推理测试...")
        response = engine.generate("你好，请用一句话介绍你自己。")

        if response and len(response) > 0:
            print(f"  ✅ 模型响应: {response[:100]}...")
            return True
        else:
            print("  ❌ 模型响应为空")
            return False

    except Exception as e:
        print(f"  ❌ 模型加载失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("=" * 60)
    print("     EdgeAI Pro - 模型测试")
    print("=" * 60)

    results = []

    # 运行测试
    results.append(("OpenVINO 安装", test_openvino_installation()))
    results.append(("optimum-intel 安装", test_optimum_intel()))
    results.append(("transformers 安装", test_transformers()))
    results.append(("模型文件", test_model_files()))

    # 只有前面都通过才测试加载
    if all(r[1] for r in results):
        results.append(("模型加载", test_model_loading()))
    else:
        print("\n[5/5] 跳过模型加载测试（依赖检查未通过）")
        results.append(("模型加载", None))

    # 打印总结
    print("\n" + "=" * 60)
    print("测试结果汇总:")
    print("=" * 60)

    all_passed = True
    for name, passed in results:
        if passed is True:
            status = "✅ 通过"
        elif passed is False:
            status = "❌ 失败"
            all_passed = False
        else:
            status = "⏭️ 跳过"
        print(f"  {name:20} {status}")

    print("=" * 60)

    if all_passed:
        print("\n🎉 所有测试通过！可以启动应用了:")
        print("   python app.py")
        return 0
    else:
        print("\n⚠️ 部分测试未通过，请根据上述提示修复问题")
        return 1


if __name__ == "__main__":
    sys.exit(main())
