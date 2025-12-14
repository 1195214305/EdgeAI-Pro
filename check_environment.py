"""
EdgeAI Pro - 环境检查脚本
用于验证 Intel 云机环境是否正确配置

运行方式：python check_environment.py
"""

import sys
import platform

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def check_python():
    print_section("Python 环境")
    print(f"  Python 版本: {sys.version}")
    print(f"  平台: {platform.platform()}")
    print(f"  处理器: {platform.processor()}")
    return sys.version_info >= (3, 10)

def check_openvino():
    print_section("OpenVINO 检查")
    try:
        import openvino as ov
        print(f"  ✓ OpenVINO 版本: {ov.__version__}")

        # 检查可用设备
        core = ov.Core()
        devices = core.available_devices
        print(f"  ✓ 可用设备: {devices}")

        # 详细设备信息
        for device in devices:
            try:
                full_name = core.get_property(device, "FULL_DEVICE_NAME")
                print(f"    - {device}: {full_name}")
            except:
                print(f"    - {device}")

        # 检查 NPU
        has_npu = "NPU" in devices
        if has_npu:
            print(f"  ✓ NPU 已检测到！可使用 NPU 加速推理")
        else:
            print(f"  ⚠ 未检测到 NPU，将使用 CPU/GPU")

        return True, has_npu
    except ImportError:
        print(f"  ✗ OpenVINO 未安装")
        print(f"    安装命令: pip install openvino optimum-intel[openvino]")
        return False, False
    except Exception as e:
        print(f"  ✗ OpenVINO 检查失败: {e}")
        return False, False

def check_torch():
    print_section("PyTorch 检查")
    try:
        import torch
        print(f"  ✓ PyTorch 版本: {torch.__version__}")
        print(f"  ✓ CUDA 可用: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"    GPU: {torch.cuda.get_device_name(0)}")
        return True
    except ImportError:
        print(f"  ✗ PyTorch 未安装")
        return False

def check_transformers():
    print_section("Transformers 检查")
    try:
        import transformers
        print(f"  ✓ Transformers 版本: {transformers.__version__}")
        return True
    except ImportError:
        print(f"  ✗ Transformers 未安装")
        return False

def check_optimum_intel():
    print_section("Optimum-Intel 检查")
    try:
        from optimum.intel import OVModelForCausalLM
        print(f"  ✓ Optimum-Intel 已安装 (支持 OpenVINO 模型加载)")
        return True
    except ImportError:
        print(f"  ✗ Optimum-Intel 未安装")
        print(f"    安装命令: pip install optimum-intel[openvino]")
        return False

def check_gradio():
    print_section("Gradio 检查")
    try:
        import gradio as gr
        print(f"  ✓ Gradio 版本: {gr.__version__}")
        return True
    except ImportError:
        print(f"  ✗ Gradio 未安装")
        return False

def check_system_resources():
    print_section("系统资源")
    try:
        import psutil

        # CPU
        cpu_count = psutil.cpu_count()
        cpu_freq = psutil.cpu_freq()
        print(f"  CPU 核心数: {cpu_count}")
        if cpu_freq:
            print(f"  CPU 频率: {cpu_freq.current:.0f} MHz")

        # 内存
        mem = psutil.virtual_memory()
        print(f"  总内存: {mem.total / (1024**3):.1f} GB")
        print(f"  可用内存: {mem.available / (1024**3):.1f} GB")
        print(f"  内存使用率: {mem.percent}%")

        # 磁盘
        disk = psutil.disk_usage('/')
        print(f"  磁盘总容量: {disk.total / (1024**3):.1f} GB")
        print(f"  磁盘可用: {disk.free / (1024**3):.1f} GB")

        return True
    except ImportError:
        print(f"  ⚠ psutil 未安装，无法检查系统资源")
        return False

def check_env_file():
    print_section("环境配置文件")
    from pathlib import Path

    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        print(f"  ✓ .env 文件存在")
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    # 隐藏敏感信息
                    if '=' in line:
                        key = line.split('=')[0]
                        print(f"    {key} = [已配置]")
        return True
    else:
        print(f"  ⚠ .env 文件不存在")
        print(f"    请运行 deploy_windows.bat 或手动创建配置")
        return False

def test_model_loading():
    print_section("模型加载测试 (可选)")
    print("  跳过模型加载测试（首次运行会自动下载）")
    print("  模型大小约 4GB，建议在网络良好时下载")
    return True

def main():
    print("""
╔══════════════════════════════════════════════════════════════╗
║           EdgeAI Pro - 环境检查工具                           ║
║        适用于 Intel Core Ultra 处理器 + Windows 11           ║
╚══════════════════════════════════════════════════════════════╝
    """)

    results = {}

    # 检查各项
    results['python'] = check_python()
    results['openvino'], results['npu'] = check_openvino()
    results['torch'] = check_torch()
    results['transformers'] = check_transformers()
    results['optimum'] = check_optimum_intel()
    results['gradio'] = check_gradio()
    results['resources'] = check_system_resources()
    results['env'] = check_env_file()

    # 总结
    print_section("检查结果总结")

    all_pass = all([
        results['python'],
        results['openvino'],
        results['transformers'],
        results['optimum'],
        results['gradio']
    ])

    if all_pass:
        print("  ✓ 核心依赖检查通过！")
        if results['npu']:
            print("  ✓ NPU 加速可用 - 推荐使用 NPU 进行推理")
            print("    设置 EDGEAI_OV_DEVICE=NPU 以启用 NPU")
        else:
            print("  ⚠ NPU 不可用 - 将使用 CPU/GPU 推理")
        print("\n  可以运行 start.bat 或 python app.py 启动应用")
    else:
        print("  ✗ 部分依赖缺失，请检查上述错误并安装缺失的包")
        print("    建议运行: pip install -r requirements.txt")

    print("\n" + "="*60)

    return 0 if all_pass else 1

if __name__ == "__main__":
    sys.exit(main())
