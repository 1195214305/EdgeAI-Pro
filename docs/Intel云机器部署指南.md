# Intel 云机器部署指南 - 从零开始

## 前置条件

你需要：
1. 已申请到 Intel 开发者云账号
2. 本地电脑能上网

---

## 第一部分：申请和访问 Intel 云机器

### 1.1 访问 Intel 开发者云

打开浏览器，访问：**https://cloud.intel.com**

### 1.2 登录账号

用你申请时的账号密码登录。

### 1.3 创建实例（如果还没创建）

1. 点击 **"Launch Instance"** 或 **"创建实例"**
2. 选择配置：
   - **镜像**: Ubuntu 22.04 (推荐)
   - **实例类型**: 选择带 GPU 或 NPU 的（如 `flex-gpu` 或 `core-ultra`）
   - **存储**: 至少 50GB
3. 点击创建，等待实例启动

### 1.4 获取连接信息

实例启动后，你会看到：
- **IP 地址**: 如 `146.152.xxx.xxx`
- **用户名**: 通常是 `ubuntu` 或 `devcloud`
- **SSH 密钥**: 下载保存到本地

---

## 第二部分：连接到云机器

### 方式一：使用 VS Code（推荐，最简单）

1. **安装 VS Code**：https://code.visualstudio.com/
2. **安装 Remote-SSH 插件**：
   - 打开 VS Code
   - 按 `Ctrl+Shift+X` 打开扩展商店
   - 搜索 `Remote - SSH`，安装它
3. **连接到云机器**：
   - 按 `F1`，输入 `Remote-SSH: Connect to Host`
   - 输入：`ubuntu@你的云机器IP地址`
   - 按提示输入密码或选择 SSH 密钥

### 方式二：使用 Windows 终端

```powershell
# 打开 PowerShell 或 CMD
ssh ubuntu@146.152.xxx.xxx

# 如果有密钥文件
ssh -i "你的密钥文件.pem" ubuntu@146.152.xxx.xxx
```

### 方式三：使用 Intel DevCloud 网页终端

1. 登录 https://cloud.intel.com
2. 找到你的实例，点击 **"Connect"** 或 **"终端"**
3. 直接在浏览器中使用命令行

---

## 第三部分：上传项目代码

### 方式一：使用 VS Code（推荐）

1. 连接到云机器后，点击左侧 **"资源管理器"**
2. 点击 **"打开文件夹"**，选择 `/home/ubuntu/`
3. 把本地的 `EdgeAI-Pro` 文件夹直接拖拽上去

### 方式二：使用 scp 命令

在你的 **本地电脑** PowerShell 中执行：

```powershell
# 上传整个项目文件夹
scp -r "F:\xiangmulianxi\端侧 AI 创新挑战赛\EdgeAI-Pro" ubuntu@你的云机器IP:/home/ubuntu/
```

### 方式三：使用 Git（如果项目在 GitHub/Gitee）

在 **云机器** 上执行：

```bash
cd /home/ubuntu
git clone https://github.com/你的用户名/EdgeAI-Pro.git
```

---

## 第四部分：一键部署（在云机器上执行）

### 4.1 进入项目目录

```bash
cd /home/ubuntu/EdgeAI-Pro
```

### 4.2 运行一键部署脚本

```bash
# 给脚本执行权限
chmod +x scripts/deploy.sh

# 执行部署
./scripts/deploy.sh
```

脚本会自动：
1. 安装 Python 虚拟环境
2. 安装所有依赖
3. 下载 Qwen 模型（约 4GB，需要等待）
4. 配置环境变量
5. 启动应用

### 4.3 手动一步步执行（如果脚本失败）

```bash
# 1. 更新系统
sudo apt update && sudo apt install -y python3-pip python3-venv git wget

# 2. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 3. 安装依赖
pip install --upgrade pip
pip install openvino optimum-intel[openvino] transformers accelerate
pip install gradio pillow modelscope

# 4. 安装项目依赖
pip install -r requirements.txt

# 5. 下载模型（这一步比较慢，耐心等待）
python scripts/download_model.py

# 6. 启动应用
python app.py
```

---

## 第五部分：访问你的应用

### 5.1 查看应用地址

启动成功后，你会看到类似：
```
Running on local URL:  http://0.0.0.0:7888
```

### 5.2 在浏览器中访问

打开浏览器，输入：
```
http://你的云机器IP:7888
```

例如：`http://146.152.123.45:7888`

### 5.3 如果无法访问

可能需要设置端口转发：

```bash
# 在本地电脑执行（建立 SSH 隧道）
ssh -L 7888:localhost:7888 ubuntu@你的云机器IP

# 然后访问
http://localhost:7888
```

---

## 第六部分：常见问题

### Q1: 模型下载太慢怎么办？

使用国内镜像：
```bash
# 设置魔搭镜像
export MODELSCOPE_CACHE=/home/ubuntu/models
python scripts/download_model.py --source modelscope
```

### Q2: 内存不足怎么办？

使用更小的模型：
```bash
# 修改环境变量
export EDGEAI_OV_MODEL_ID=OpenVINO/Qwen2-VL-2B-Instruct-ov
```

### Q3: GPU/NPU 无法使用？

检查设备：
```bash
# 检查 OpenVINO 可用设备
python -c "from openvino import Core; print(Core().available_devices)"
```

### Q4: 如何后台运行？

使用 screen 或 tmux：
```bash
# 安装 screen
sudo apt install screen

# 创建会话
screen -S edgeai

# 运行应用
python app.py

# 按 Ctrl+A 然后 D 离开会话（应用继续运行）

# 重新进入会话
screen -r edgeai
```

---

## 第七部分：验证功能

### 7.1 测试模型

```bash
python scripts/test_model.py
```

### 7.2 测试功能模块

```bash
python -m pytest tests/ -v
```

---

## 快速命令参考

```bash
# 启动应用
source venv/bin/activate && python app.py

# 后台启动
nohup python app.py > app.log 2>&1 &

# 查看日志
tail -f app.log

# 停止应用
pkill -f "python app.py"

# 重新下载模型
python scripts/download_model.py --force
```
