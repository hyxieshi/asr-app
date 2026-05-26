import json
import os

CONFIG_DIR = os.path.expanduser("~/.config/asr-app")
CONFIG_PATH = os.path.join(CONFIG_DIR, "config.json")

DEFAULT_CONFIG = {
    "hotkey": {
        "ctrl": False,
        "option": False,
        "cmd": False,
        "shift": False,
        "fn": True,
        "keycode": 44,
        "key_name": "/"
    },
    "language": "",
    "max_duration": 60,
    "omlx_url": "http://127.0.0.1:8080/v1/audio/transcriptions",
    "omlx_model": "Qwen3-ASR-1.7B-8bit",
    "omlx_api_key": "xikeyoumeipaizhao"
}


def load():
    try:
        with open(CONFIG_PATH) as f:
            cfg = json.load(f)
            merged = DEFAULT_CONFIG.copy()
            merged.update(cfg)
            hk = merged["hotkey"]
            hk_default = DEFAULT_CONFIG["hotkey"]
            for k in hk_default:
                hk.setdefault(k, hk_default[k])
            return merged
    except (FileNotFoundError, json.JSONDecodeError):
        save(DEFAULT_CONFIG)
        return dict(DEFAULT_CONFIG)


def save(cfg):
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(CONFIG_PATH, "w") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)


def open_in_editor():
    os.system(f"open -t {CONFIG_PATH}")