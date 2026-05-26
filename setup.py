from setuptools import setup

APP = ["main.py"]
DATA_FILES = []
OPTIONS = {
    "argv_emulation": False,
    "packages": ["rumps", "pyaudio", "requests", "Quartz", "AppKit"],
    "plist": {
        "CFBundleName": "ASR",
        "CFBundleDisplayName": "ASR 语音转录",
        "CFBundleIdentifier": "com.user.asr-app",
        "CFBundleVersion": "1.0.0",
        "CFBundleShortVersionString": "1.0.0",
        "NSHumanReadableCopyright": "",
        "LSUIElement": True,
        "NSMicrophoneUsageDescription": "需要麦克风权限来录制语音",
    },
}

setup(
    app=APP,
    data_files=DATA_FILES,
    options={"py2app": OPTIONS},
    setup_requires=["py2app"],
)