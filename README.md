# 🎙️ ASR-App — 说完即所得

> 按住，说话，松开。文字自动出现在光标处。
> 
> 不用打开任何 App，不用等转圈，不用联网。

**25+ 语言 · 本地运行 · 菜单栏常驻 · 一键粘贴**

基于 [oMLX](https://github.com/omlx-community/omlx) + Qwen3-ASR，语音转文字从未如此丝滑。

## 前置条件

- macOS
- [oMLX](https://github.com/omlx-community/omlx) 已运行，Qwen3-ASR-1.7B-8bit 模型已加载
- 确认 `curl http://127.0.0.1:8080/v1/models` 返回模型列表

## 安装

```bash
cd asr-app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 启动应用

```bash
source .venv/bin/activate
python3 main.py
```

菜单栏出现 ASR 图标，点击展开菜单。

## 使用方式

1. **录音**：按住热键（默认 `fn + /`）开始录音
2. **转录**：松开热键自动调用 oMLX 转录
3. **输出**：转录文本自动粘贴到当前光标位置

如果 oMLX 服务未启动，点击录音时会弹出通知提示。

## 设置热键

菜单 → `设置快捷键...` → 菜单项变为 `⏳ 请按下快捷键...` → 按下你想要的组合键 → 即时生效

## 权限配置（首次使用必做）

### 1. 麦克风权限

运行后 macOS 会自动弹出提示 → **允许**

### 2. 辅助功能权限（模拟粘贴）

系统设置 → 隐私与安全性 → 辅助功能 → 添加运行 Python 的终端或 Python 本身：

- `/opt/homebrew/bin/python3.13`
- 或 Terminal.app / iTerm.app

## 修改其他设置

菜单 → `打开配置文件` → 编辑 `~/.config/asr-app/config.json`

```json
{
  "language": "",
  "max_duration": 60,
  "omlx_url": "http://127.0.0.1:8080/v1/audio/transcriptions",
  "omlx_model": "Qwen3-ASR-1.7B-8bit",
  "omlx_api_key": "your-api-key"
}
```

- `language`：留空为自动检测中英文，也可设为 `"zh"`、`"en"`、`"yue"` 等
- `max_duration`：最长录音秒数

## 开机自启

plist 文件已包含在仓库中，注册即可：

```bash
cp com.user.asr-app.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.user.asr-app.plist
```

取消自启：

```bash
launchctl unload ~/Library/LaunchAgents/com.user.asr-app.plist
```

## 一键安装

```bash
git clone https://github.com/hyxieshi/asr-app.git
cd asr-app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

## 项目结构

```
asr-app/
├── main.py          # 入口，隐藏 Dock 图标
├── app.py           # 主应用：菜单栏 UI、录音控制、转录调度
├── recorder.py      # PyAudio 录音
├── transcriber.py   # oMLX API 转录请求
├── typer.py         # 剪贴板写入 + 模拟粘贴
├── hotkey.py        # 全局热键（CGEventTap）
├── config.py        # 配置文件读写
├── requirements.txt # 依赖
├── setup.py         # py2app 打包配置
└── com.user.asr-app.plist  # launchd 自启配置
```

---

## 🤖 Agent 说明

> 专为 AI Agent（Claude / Cursor / Copilot）设计的快速参考

### 核心架构

- **技术栈**: Python 3 + PyAudio + rumps (macOS 菜单栏)
- **ASR 引擎**: oMLX 本地服务 (OpenAI 兼容 API)
- **模型**: Qwen3-ASR-1.7B-8bit
- **平台**: macOS only (依赖 CGEventTap、NSPasteboard)

### 关键文件速查

| 文件 | 职责 | 修改场景 |
|------|------|----------|
| `app.py` | 主逻辑 + UI | 添加菜单项、修改录音流程 |
| `hotkey.py` | 全局热键 | 更改热键实现、添加新快捷键 |
| `transcriber.py` | ASR 调用 | 更换 ASR 服务、调整请求参数 |
| `config.py` | 配置管理 | 添加新配置项 |
| `typer.py` | 文字输出 | 修改粘贴行为、支持其他输出方式 |

### 数据流

```
热键按下 → recorder.py 录音 → 热键松开 → transcriber.py 调用 oMLX API
                                          ↓
                              typer.py 写入剪贴板 + 模拟 Cmd+V
```

### 配置文件位置

- 用户配置: `~/.config/asr-app/config.json`
- 日志: `/tmp/asr-app.log`, `/tmp/asr-app.err`

### 常见修改任务

| 需求 | 修改文件 | 关键函数 |
|------|----------|----------|
| 更换热键 | `config.py` | `DEFAULT_CONFIG["hotkey"]` |
| 支持新 ASR 服务 | `transcriber.py` | `transcribe()` |
| 添加菜单项 | `app.py` | `setup_menu()` |
| 修改录音参数 | `recorder.py` | `record()` |
| 改变输出方式 | `typer.py` | `type_text()` |

### 依赖

```
rumps        # macOS 菜单栏框架
pyaudio      # 音频录制
requests     # HTTP 请求
pyperclip    # 剪贴板操作
```
