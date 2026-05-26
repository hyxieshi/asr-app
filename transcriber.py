import requests

from config import load


def transcribe(audio_path):
    cfg = load()
    headers = {"Authorization": f"Bearer {cfg['omlx_api_key']}"}
    files = {"file": open(audio_path, "rb")}
    data = {"model": cfg["omlx_model"]}
    if cfg.get("language"):
        data["language"] = cfg["language"]
    try:
        resp = requests.post(
            cfg["omlx_url"],
            headers=headers,
            files=files,
            data=data,
            timeout=60,
        )
        resp.raise_for_status()
        result = resp.json()
        return result.get("text", "")
    except Exception as e:
        raise RuntimeError(f"转录失败: {e}")