from PIL import Image
import os

# Path
base_dir = r"F:\xiangmulianxi\端侧 AI 创新挑战赛\EdgeAI-Pro\assets"
src_path = os.path.join(base_dir, "icons.png")

if not os.path.exists(src_path):
    print(f"Error: {src_path} not found")
    exit(1)

# Open image
img = Image.open(src_path)
w, h = img.size

# Assuming 2x2 grid
# Top-Left: Scroll
# Top-Right: Brush
# Bottom-Left: Bamboo
# Bottom-Right: Seal

mid_w = w // 2
mid_h = h // 2

icons = {
    "icon_scroll.png": (0, 0, mid_w, mid_h),
    "icon_brush.png": (mid_w, 0, w, mid_h),
    "icon_bamboo.png": (0, mid_h, mid_w, h),
    "icon_seal.png": (mid_w, mid_h, w, h)
}

for name, box in icons.items():
    crop = img.crop(box)
    # Optional: Add padding/resize if needed, but raw crop is fine for now
    save_path = os.path.join(base_dir, name)
    crop.save(save_path)
    print(f"Saved {name}")
