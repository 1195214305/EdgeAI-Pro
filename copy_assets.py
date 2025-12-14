import shutil
import os

src_dir = r"C:\Users\chentao\.gemini\antigravity\brain\a6b127a7-731e-4536-b4d5-f3a05139c561"
dst_dir = r"F:\xiangmulianxi\端侧 AI 创新挑战赛\EdgeAI-Pro\assets"

files = {
    "ink_sunset_glow_1765613608267.png": "scene_sunset.png",
    "ink_flying_geese_1765613623715.png": "scene_geese.png",
    "ink_mountains_side_1765613643885.png": "scene_mountains.png",
    "ink_lotus_corner_1765613662787.png": "scene_lotus.png",
    "ink_bamboo_corner_1765613680442.png": "scene_bamboo.png"
}

for src_name, dst_name in files.items():
    src_path = os.path.join(src_dir, src_name)
    dst_path = os.path.join(dst_dir, dst_name)
    print(f"Copying {src_path} -> {dst_path}")
    try:
        shutil.copy2(src_path, dst_path)
        print("Success")
    except Exception as e:
        print(f"Error: {e}")
