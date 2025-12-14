"""
创建合成背景图

将四张装饰图片（落日、飞雁、荷花、竹子）合成到背景图上，
形成一张完整的固定背景，避免滚动时装饰元素跟随内容移动。
"""

from PIL import Image
from pathlib import Path

def create_composite_background():
    """创建合成背景图"""
    assets_dir = Path(__file__).parent / "assets"
    
    # 目标尺寸 (使用更大的尺寸以适应不同屏幕)
    target_width = 1920
    target_height = 1200  # 更高以适应不同屏幕比例
    
    # 加载背景图
    bg_path = assets_dir / "bg.png"
    bg = Image.open(bg_path).convert("RGBA")
    
    # 缩放背景图到目标尺寸
    bg = bg.resize((target_width, target_height), Image.Resampling.LANCZOS)
    
    # 加载装饰图片
    sunset = Image.open(assets_dir / "scene_sunset.png").convert("RGBA")
    geese = Image.open(assets_dir / "scene_geese.png").convert("RGBA")
    lotus = Image.open(assets_dir / "scene_lotus.png").convert("RGBA")
    bamboo = Image.open(assets_dir / "scene_bamboo.png").convert("RGBA")
    
    # 调整装饰图片大小 - 稍微放大一些，确保可见
    # 左上 落日
    sunset_size = (280, 280)
    sunset = sunset.resize(sunset_size, Image.Resampling.LANCZOS)
    
    # 右上 飞雁
    geese_size = (220, 132)
    geese = geese.resize(geese_size, Image.Resampling.LANCZOS)
    
    # 左下 荷花
    lotus_size = (200, 200)
    lotus = lotus.resize(lotus_size, Image.Resampling.LANCZOS)
    
    # 右下 竹子
    bamboo_size = (160, 240)
    bamboo = bamboo.resize(bamboo_size, Image.Resampling.LANCZOS)
    
    # 调整透明度
    def adjust_opacity(img, opacity):
        """调整图片透明度"""
        alpha = img.split()[3]
        alpha = alpha.point(lambda p: int(p * opacity))
        img.putalpha(alpha)
        return img
    
    # 应用透明度
    sunset = adjust_opacity(sunset, 0.9)
    geese = adjust_opacity(geese, 0.8)
    lotus = adjust_opacity(lotus, 0.85)
    bamboo = adjust_opacity(bamboo, 0.85)
    
    # 粘贴装饰图片到背景
    # 位置更靠内一些，避免被 cover 模式裁切
    
    # 左上角 - 落日 (从角落偏移一点)
    bg.paste(sunset, (20, 20), sunset)
    
    # 右上角 - 飞雁 (距右边距120px，顶部60px)
    geese_x = target_width - geese_size[0] - 120
    bg.paste(geese, (geese_x, 60), geese)
    
    # 左下角 - 荷花 (距左20px，距底20px)
    lotus_y = target_height - lotus_size[1] - 20
    bg.paste(lotus, (20, lotus_y), lotus)
    
    # 右下角 - 竹子 (距右20px，距底20px)
    bamboo_x = target_width - bamboo_size[0] - 20
    bamboo_y = target_height - bamboo_size[1] - 20
    bg.paste(bamboo, (bamboo_x, bamboo_y), bamboo)
    
    # 保存合成背景
    output_path = assets_dir / "bg_with_decor.png"
    bg.save(output_path, "PNG")
    print(f"✅ 合成背景已保存到: {output_path}")
    print(f"   尺寸: {target_width}x{target_height}")
    
    return output_path


if __name__ == "__main__":
    create_composite_background()
