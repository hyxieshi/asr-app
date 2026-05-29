import threading
import Quartz

from config import load, save

KEYCODE_MAP = {
    0: "A", 1: "S", 2: "D", 3: "F", 4: "H", 5: "G", 6: "Z", 7: "X",
    8: "C", 9: "V", 11: "B", 12: "Q", 13: "W", 14: "E", 15: "R",
    16: "Y", 17: "T", 18: "1", 19: "2", 20: "3", 21: "4", 22: "6",
    23: "5", 24: "=", 25: "9", 26: "7", 27: "-", 28: "8", 29: "0",
    30: "]", 31: "O", 32: "U", 33: "[", 34: "I", 35: "P", 36: "Return",
    37: "L", 38: "J", 39: "'", 40: "K", 41: ";", 42: "\\", 43: ",",
    44: "/", 45: "N", 46: "M", 47: ".", 48: "Tab", 49: "Space",
    50: "`", 51: "Delete", 53: "Escape",
}


def _modifier_flags(flags):
    return {
        "ctrl": bool(flags & Quartz.kCGEventFlagMaskControl),
        "option": bool(flags & Quartz.kCGEventFlagMaskAlternate),
        "cmd": bool(flags & Quartz.kCGEventFlagMaskCommand),
        "shift": bool(flags & Quartz.kCGEventFlagMaskShift),
        "fn": bool(flags & Quartz.kCGEventFlagMaskSecondaryFn),
    }


def _hotkey_labels(hk):
    parts = []
    if hk.get("ctrl"): parts.append("⌃")
    if hk.get("option"): parts.append("⌥")
    if hk.get("cmd"): parts.append("⌘")
    if hk.get("shift"): parts.append("⇧")
    if hk.get("fn"): parts.append("fn")
    parts.append(hk.get("key_name", "?"))
    return "".join(parts)


def _hotkey_matches(hk, flags, keycode):
    return (
        flags["ctrl"] == hk["ctrl"]
        and flags["option"] == hk["option"]
        and flags["cmd"] == hk["cmd"]
        and flags["shift"] == hk["shift"]
        and flags["fn"] == hk["fn"]
        and keycode == hk["keycode"]
    )


class HotkeyListener:
    def __init__(self, on_press=None, on_release=None):
        self.on_press = on_press
        self.on_release = on_release
        self.setup_mode = False
        self.setup_callback = None
        self._tap = None
        self._runloop_source = None
        self._thread = None
        self._running = False
        self._active_keycode = None
        self._cached_hk = None

    def start(self):
        if self._running:
            return
        self._running = True
        self._cached_hk = load().get("hotkey", {})
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        if self._tap:
            Quartz.CFRunLoopStop(Quartz.CFRunLoopGetCurrent())

    def _run(self):
        def callback(proxy, _type, event, refcon):
            try:
                if not self._running:
                    return event
                if _type not in (Quartz.kCGEventKeyDown, Quartz.kCGEventKeyUp,
                                 Quartz.kCGEventFlagsChanged):
                    return event
                ns_flags = Quartz.CGEventGetFlags(event)
                flags = _modifier_flags(ns_flags)
                keycode = Quartz.CGEventGetIntegerValueField(
                    event, Quartz.kCGKeyboardEventKeycode
                )
                if self.setup_mode and _type == Quartz.kCGEventKeyDown:
                    cfg = load()
                    cfg["hotkey"]["ctrl"] = flags["ctrl"]
                    cfg["hotkey"]["option"] = flags["option"]
                    cfg["hotkey"]["cmd"] = flags["cmd"]
                    cfg["hotkey"]["shift"] = flags["shift"]
                    cfg["hotkey"]["keycode"] = keycode
                    cfg["hotkey"]["key_name"] = KEYCODE_MAP.get(keycode, f"Key{keycode}")
                    save(cfg)
                    self.setup_mode = False
                    self._cached_hk = cfg["hotkey"]
                    if self.setup_callback:
                        self.setup_callback(cfg["hotkey"])
                    return None
                if self.setup_mode:
                    return event
                hk = self._cached_hk or load().get("hotkey", {})
                if _type == Quartz.kCGEventKeyDown and _hotkey_matches(hk, flags, keycode):
                    if self._active_keycode == keycode:
                        return None
                    self._active_keycode = keycode
                    if self.on_press:
                        self.on_press()
                    return None
                if _type == Quartz.kCGEventKeyUp and keycode == self._active_keycode:
                    self._active_keycode = None
                    if self.on_release:
                        self.on_release()
                    return None
                return event
            except Exception:
                return event

        event_mask = (
            (1 << Quartz.kCGEventKeyDown)
            | (1 << Quartz.kCGEventKeyUp)
            | (1 << Quartz.kCGEventFlagsChanged)
        )
        self._tap = Quartz.CGEventTapCreate(
            Quartz.kCGSessionEventTap,
            Quartz.kCGHeadInsertEventTap,
            Quartz.kCGEventTapOptionDefault,
            event_mask,
            callback,
            None,
        )
        if not self._tap:
            return
        self._runloop_source = Quartz.CFMachPortCreateRunLoopSource(
            None, self._tap, 0
        )
        Quartz.CFRunLoopAddSource(
            Quartz.CFRunLoopGetCurrent(),
            self._runloop_source,
            Quartz.kCFRunLoopDefaultMode,
        )
        Quartz.CFRunLoopRun()