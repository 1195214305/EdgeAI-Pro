"""
将装饰图片合成到背景图上
"""
from PIL import Image
from pathlib import Path

ASSETS_DIR = Path(r"F:\xiangmulianxi\端侧 AI 创新挑战赛\EdgeAI-Pro\assets")

# 目标尺寸 (适合 1920x1080 显示器)
TARGET_WIDTH = 1920
TARGET_HEIGHT = 1080

def composite_background():
    # 加载原始背景
    bg_path = ASSETS_DIR / "bg.png"
    bg = Image.open(bg_path).convert("RGBA")
    
    # 调整背景到目标尺寸
    bg = bg.resize((TARGET_WIDTH, TARGET_HEIGHT), Image.Resampling.LANCZOS)
    
    # 加载装饰图片
    sunset = Image.open(ASSETS_DIR / "scene_sunset.png").convert("RGBA")
    geese = Image.open(ASSETS_DIR / "scene_geese.png").convert("RGBA")
    lotus = Image.open(ASSETS_DIR / "scene_lotus.png").convert("RGBA")
    bamboo = Image.open(ASSETS_DIR / "scene_bamboo.png").convert("RGBA")
    
    # 调整装饰图片大小
    sunset = sunset.resize((250, 250), Image.Resampling.LANCZOS)
    geese = geese.resize((300, 180), Image.Resampling.LANCZOS)
    lotus = lotus.resize((280, 280), Image.Resampling.LANCZOS)
    bamboo = bamboo.resize((250, 350), Image.Resampling.LANCZOS)
    
    # 粘贴到背景上 (使用 alpha 通道作为蒙版)
    # 左上角 - 落日
    bg.paste(sunset, (0, 0), sunset)
    
    # 右上角 - 飞雁
    bg.paste(geese, (TARGET_WIDTH - geese.width, 0), geese)
    
    # 左下角 - 荷花
    bg.paste(lotus, (0, TARGET_HEIGHT - lotus.height), lotus)
    
    # 右下角 - 竹子
    bg.paste(bamboo, (TARGET_WIDTH - bamboo.width, TARGET_HEIGHT - bamboo.height), bamboo)
    
    # 保存新背景
    output_path = ASSETS_DIR / "bg_composite.png"
    bg.save(output_path, "PNG")
    print(f"合成背景已保存到: {output_path}")
    
    return output_path

if __name__ == "__main__":
    composite_background()
