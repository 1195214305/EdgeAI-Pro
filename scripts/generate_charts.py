"""
EdgeAI Pro - 图表生成脚本
用于生成比赛提交材料中需要的性能对比图表

运行方式：python scripts/generate_charts.py
输出目录：提交材料/charts/
"""

import os
from pathlib import Path

# 尝试导入绑定库
try:
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
    matplotlib.rcParams['axes.unicode_minus'] = False
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False
    print("警告: matplotlib 未安装，将生成文本报告")

# 输出目录
OUTPUT_DIR = Path(__file__).parent.parent.parent / "提交材料" / "charts"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def generate_performance_comparison():
    """生成性能对比图表"""
    if not HAS_MATPLOTLIB:
        return generate_text_report()

    # 数据
    metrics = ['推理速度\n(tokens/s)', '内存占用\n(GB)', '首次加载\n(秒)']
    int4_values = [25, 6, 15]
    fp16_values = [8, 16, 45]

    x = range(len(metrics))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 6))

    bars1 = ax.bar([i - width/2 for i in x], int4_values, width,
                   label='INT4-OpenVINO', color='#2E86AB')
    bars2 = ax.bar([i + width/2 for i in x], fp16_values, width,
                   label='FP16 原始', color='#A23B72')

    ax.set_ylabel('数值', fontsize=12)
    ax.set_title('EdgeAI Pro 性能对比 (Qwen2-VL-7B)', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(metrics)
    ax.legend()

    # 添加数值标签
    def add_labels(bars):
        for bar in bars:
            height = bar.get_height()
            ax.annotate(f'{height}',
                       xy=(bar.get_x() + bar.get_width() / 2, height),
                       xytext=(0, 3),
                       textcoords="offset points",
                       ha='center', va='bottom', fontsize=11)

    add_labels(bars1)
    add_labels(bars2)

    plt.tight_layout()

    output_path = OUTPUT_DIR / "performance_comparison.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()

    print(f"✓ 性能对比图已保存: {output_path}")
    return output_path


def generate_feature_distribution():
    """生成功能分布饼图"""
    if not HAS_MATPLOTLIB:
        return None

    categories = [
        '智能文档处理 (15)',
        '智能办公助手 (18)',
        '智能学习助手 (15)',
        '智能创作中心 (16)',
        '智能生活助手 (14)',
        '专业行业应用 (18)',
        '图像视觉处理 (12)',
        '问答对话 (12)'
    ]
    counts = [15, 18, 15, 16, 14, 18, 12, 12]
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4',
              '#FFEAA7', '#DDA0DD', '#98D8C8', '#F7DC6F']

    fig, ax = plt.subplots(figsize=(10, 8))

    wedges, texts, autotexts = ax.pie(
        counts,
        labels=categories,
        autopct='%1.0f%%',
        colors=colors,
        startangle=90,
        explode=[0.02] * 8
    )

    ax.set_title('EdgeAI Pro 120功能分布', fontsize=14, fontweight='bold')

    plt.tight_layout()

    output_path = OUTPUT_DIR / "feature_distribution.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()

    print(f"✓ 功能分布图已保存: {output_path}")
    return output_path


def generate_architecture_text():
    """生成文本版架构图（用于无matplotlib环境）"""
    architecture = """
╔══════════════════════════════════════════════════════════════╗
║                    EdgeAI Pro 系统架构                        ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║    ┌─────────────────────────────────────────────────────┐   ║
║    │                    用户界面层                         │   ║
║    │         Gradio Web UI (新中式水墨风格)                │   ║
║    └───────────────────────┬─────────────────────────────┘   ║
║                            │                                  ║
║    ┌───────────────────────▼─────────────────────────────┐   ║
║    │                   功能路由层                          │   ║
║    │    ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐          │   ║
║    │    │文档 │ │办公 │ │学习 │ │创作 │ │...  │          │   ║
║    │    └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘          │   ║
║    └───────┼───────┼───────┼───────┼───────┼─────────────┘   ║
║            └───────┴───────┼───────┴───────┘                  ║
║                            │                                  ║
║    ┌───────────────────────▼─────────────────────────────┐   ║
║    │                  高级功能层                           │   ║
║    │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐│   ║
║    │  │AI Agent  │ │性能监控  │ │增量学习  │ │记忆系统  ││   ║
║    │  │任务编排  │ │热切换    │ │个性化    │ │跨会话    ││   ║
║    │  └──────────┘ └──────────┘ └──────────┘ └──────────┘│   ║
║    └───────────────────────┬─────────────────────────────┘   ║
║                            │                                  ║
║    ┌───────────────────────▼─────────────────────────────┐   ║
║    │                  模型推理层                           │   ║
║    │              Qwen2-VL-7B-Instruct                     │   ║
║    │                (INT4 量化)                            │   ║
║    └───────────────────────┬─────────────────────────────┘   ║
║                            │                                  ║
║    ┌───────────────────────▼─────────────────────────────┐   ║
║    │                OpenVINO Runtime                       │   ║
║    │  ┌──────────┐   ┌──────────┐   ┌──────────┐          │   ║
║    │  │   NPU    │   │   GPU    │   │   CPU    │          │   ║
║    │  │ (优先)   │   │ (备选)   │   │ (兜底)   │          │   ║
║    │  └──────────┘   └──────────┘   └──────────┘          │   ║
║    └─────────────────────────────────────────────────────┘   ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
"""

    output_path = OUTPUT_DIR / "architecture.txt"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(architecture)

    print(f"✓ 架构图(文本版)已保存: {output_path}")
    return output_path


def generate_text_report():
    """生成文本报告（当matplotlib不可用时）"""
    report = """
EdgeAI Pro 性能报告
==================

性能对比 (Qwen2-VL-7B)
----------------------

| 指标 | INT4-OpenVINO | FP16 原始 | 提升 |
|------|---------------|-----------|------|
| 推理速度 | 25 tokens/s | 8 tokens/s | 3.1x |
| 内存占用 | 6 GB | 16 GB | -62% |
| 首次加载 | 15 秒 | 45 秒 | -67% |


功能分布 (共120项)
------------------

智能文档处理: ████████████████ 15项 (12.5%)
智能办公助手: ██████████████████ 18项 (15.0%)
智能学习助手: ████████████████ 15项 (12.5%)
智能创作中心: ████████████████ 16项 (13.3%)
智能生活助手: ██████████████ 14项 (11.7%)
专业行业应用: ██████████████████ 18项 (15.0%)
图像视觉处理: ████████████ 12项 (10.0%)
问答对话:     ████████████ 12项 (10.0%)


技术栈
------
• 模型: Qwen2-VL-7B-Instruct (INT4量化)
• 框架: OpenVINO 2024.0 + Optimum-Intel
• 硬件: Intel Core Ultra (NPU/GPU/CPU)
• 界面: Gradio 4.0
"""

    output_path = OUTPUT_DIR / "performance_report.txt"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(report)

    print(f"✓ 性能报告已保存: {output_path}")
    return output_path


def main():
    print("=" * 50)
    print("EdgeAI Pro 图表生成工具")
    print("=" * 50)
    print()

    # 生成各种图表
    generate_performance_comparison()
    generate_feature_distribution()
    generate_architecture_text()

    print()
    print("=" * 50)
    print(f"所有文件已保存到: {OUTPUT_DIR}")
    print("=" * 50)


if __name__ == "__main__":
    main()
