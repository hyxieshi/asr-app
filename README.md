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
