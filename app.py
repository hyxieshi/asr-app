import threading
import queue
import rumps

from config import load, open_in_editor
from recorder import Recorder
from transcriber import transcribe
from typer import type_text
from hotkey import HotkeyListener, _hotkey_labels


class AsrApp(rumps.App):
    def __init__(self):
        cfg = load()
        hk_label = _hotkey_labels(cfg["hotkey"])
        super().__init__("ASR", title="ASR", quit_button=None)
        self.toggle_item = rumps.MenuItem(
            f"录音 ({hk_label})", callback=self.click_toggle
        )
        self.setup_item = rumps.MenuItem("设置快捷键...", callback=self.start_setup)
        self.menu = [
            self.toggle_item,
            None,
            self.setup_item,
            rumps.MenuItem("打开配置文件", callback=lambda _: open_in_editor()),
            None,
            rumps.MenuItem("退出", callback=lambda _: rumps.quit_application()),
        ]
        self.recorder = Recorder()
        self.recording = False
        self._q = queue.Queue()

        self._poll_timer = rumps.Timer(self._tick, 0.05)
        self._poll_timer.start()

        self.listener = HotkeyListener(
            on_press=lambda: self._q.put("start"),
            on_release=lambda: self._q.put("stop"),
        )
        self.listener.start()

    def _tick(self, sender):
        while not self._q.empty():
            action = self._q.get_nowait()
            if action == "start":
                self._start_ui()
            elif action == "stop":
                self._stop_ui()
            elif action == "setup_done":
                self._setup_done_ui()
            elif action == "reset_ui":
                self._reset_ui()

    def click_toggle(self, sender):
        if self.recording:
            self._stop_ui()
        else:
            self._start_ui()

    def _start_ui(self):
        if self.recording:
            return
        if not self._check_service():
            self._notify("ASR 不可用", "oMLX 服务未启动，请先启动 oMLX")
            return
        self.recording = True
        self.title = "● ASR"
        self.toggle_item.title = "停止录音"
        try:
            self.recorder.start()
        except Exception as e:
            self._notify("录音失败", str(e))
            self._reset_ui()

    def _check_service(self):
        try:
            import requests
            cfg = load()
            requests.get(
                cfg["omlx_url"].rsplit("/", 1)[0] + "/models",
                headers={"Authorization": f"Bearer {cfg['omlx_api_key']}"},
                timeout=3,
            )
            return True
        except Exception:
            return False

    def _stop_ui(self):
        if not self.recording:
            return
        self.recording = False
        self.title = "⋯ ASR"
        self.toggle_item.title = "转录中..."
        self.toggle_item.set_callback(None)
        threading.Thread(target=self._do_final_transcribe, daemon=True).start()

    def _do_final_transcribe(self):
        path = self.recorder.stop()
        if path:
            try:
                text = transcribe(path)
                if text.strip():
                    type_text(text)
            except Exception as e:
                self._notify("转录失败", str(e))
            finally:
                self.recorder.cleanup(path)
        self._q.put("reset_ui")

    def _reset_ui(self):
        cfg = load()
        hk_label = _hotkey_labels(cfg["hotkey"])
        self.title = "ASR"
        self.toggle_item.title = f"录音 ({hk_label})"
        self.toggle_item.set_callback(self.click_toggle)
        self.recording = False

    def _notify(self, title, msg):
        rumps.notification("ASR", title, msg, sound=False)

    def start_setup(self, sender):
        self.setup_item.title = "⏳ 请按下快捷键..."
        self.setup_item.set_callback(None)
        self.listener.setup_mode = True
        self.listener.setup_callback = lambda hk: self._q.put("setup_done")

    def _setup_done_ui(self):
        cfg = load()
        hk_label = _hotkey_labels(cfg["hotkey"])
        self._reset_ui()
        self.setup_item.title = "设置快捷键..."
        self.setup_item.set_callback(self.start_setup)
        rumps.notification("ASR", "快捷键已设置", hk_label, sound=False)
