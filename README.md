# Podcast Generation System

[![GitHub](https://img.shields.io/badge/GitHub-thebingx/mypodcast-blue.svg)](https://github.com/thebingx/mypodcast)

一个基于 Minimax API 的播客生成系统，可以将文本脚本转换为双人对话播客音频。

## 功能特性

- 🎙️ **双人对话生成**: 支持周知衡和晓然两个角色的语音合成
- 🔄 **自动音频拼接**: 支持片头、对话、片尾的自动拼接
- 🌐 **Web 界面**: 提供 FastAPI Web 界面进行操作
- 💾 **历史记录**: 自动保存 API 响应和生成记录
- 📊 **数据管理**: 结构化的数据存储和管理

## 项目结构

```
mypodcast/
├── app.py              # FastAPI Web 应用
├── makepodcast.py      # 播客生成核心脚本
├── combine.py          # 音频拼接工具
├── requirements.txt    # Python 依赖
├── script.txt          # 播客脚本示例
├── .env               # 环境变量配置
├── static/            # 静态文件
│   ├── index.html     # Web 界面
│   └── ...
├── api_responses/     # API 响应记录
├── data/              # 生成的数据
└── __pycache__/       # Python 缓存
```

## 快速开始

### 1. 克隆仓库

```bash
git clone https://github.com/thebingx/mypodcast.git
cd mypodcast
```

### 2. 环境配置

```bash
# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# 或 .venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件并填入你的 Minimax API 配置：

```env
VOICE_ID_XIA_XIAORAN=你的晓然语音ID
VOICE_ID_ZHOU_ZHIHENG=你的周知衡语音ID
GROUP_ID=你的组ID
API_KEY=你的API密钥
```

### 3. 使用方法

#### 方式一：Web 界面 (推荐)

```bash
python app.py
```

访问 `http://localhost:8000` 使用 Web 界面。

#### 方式二：命令行工具

```bash
# 生成播客
python makepodcast.py script.txt

# 拼接音频
python combine.py
```

## 脚本格式

脚本文件需要按照以下格式编写：

```
周： 大家好，欢迎收听《读解全球报告》。我是周知衡。
夏： 大家好，我是晓然。今天我们要聊的话题是...
```

每行以 `周：` 或 `夏：` 开头，后面跟着对话内容。

## API 参考

本项目使用 Minimax 的文本转语音 API：

- **API 端点**: `https://api.minimaxi.com/v1/t2a_v2`
- **支持语音**: 
  - 周知衡 (VOICE_ID_ZHOU_ZHIHENG)
  - 晓然 (VOICE_ID_XIA_XIAORAN)

## 数据存储

- `api_responses/`: 保存所有 API 响应的原始数据
- `data/`: 按时间戳组织的生成数据
- `static/`: Web 静态资源

## 依赖说明

主要依赖：
- `fastapi`: Web 框架
- `pydub`: 音频处理
- `requests`: HTTP 客户端
- `python-dotenv`: 环境变量管理
- `natsort`: 自然排序

## 开发说明

### Web 界面功能
- 上传脚本文件
- 实时生成进度显示
- 历史记录查看
- 音频下载

### 后端 API
- `/`: 主页面
- `/generate`: 生成播客
- `/status`: 查询状态
- `/download`: 下载音频

## 许可证

MIT License