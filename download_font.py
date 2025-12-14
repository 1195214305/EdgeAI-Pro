"""
下载思源宋体 (Source Han Serif SC) 到 assets/fonts 目录
禁用 SSL 验证以绕过证书问题
"""
import os
import ssl
import urllib.request

# 禁用 SSL 验证
ssl._create_default_https_context = ssl._create_unverified_context

save_dir = r"F:\xiangmulianxi\端侧 AI 创新挑战赛\EdgeAI-Pro\assets\fonts"
save_path = os.path.join(save_dir, "SourceHanSerifSC-Regular.otf")

# 使用阿里云 CDN 镜像
url = "https://at.alicdn.com/t/font_1809166_8pv0dsgb25r.otf"

print(f"正在下载思源宋体...")

try:
    opener = urllib.request.build_opener()
    opener.addheaders = [('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/91.0')]
    urllib.request.install_opener(opener)
    
    urllib.request.urlretrieve(url, save_path)
    size = os.path.getsize(save_path)
    print(f"下载完成: {save_path}")
    print(f"文件大小: {size / 1024 / 1024:.2f} MB")
    
except Exception as e:
    print(f"下载失败: {e}")
    
    # 备选：使用 Google Fonts WOFF2 格式
    print("\n尝试下载 WOFF2 格式...")
    woff_url = "https://fonts.gstatic.com/s/notoserif/v23/ga6saw1J5X9T9RW6j9bNfFoWUCn8LQ.woff2"
    woff_path = os.path.join(save_dir, "NotoSerifSC-Regular.woff2")
    try:
        urllib.request.urlretrieve(woff_url, woff_path)
        print(f"WOFF2 下载完成: {woff_path}")
    except Exception as e2:
        print(f"WOFF2 下载也失败: {e2}")
        print("\n请手动下载思源宋体并放入 assets/fonts 目录")
