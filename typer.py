import subprocess
import time
import threading

_type_lock = threading.Lock()


def type_text(text):
    with _type_lock:
        p = subprocess.Popen(["pbcopy"], stdin=subprocess.PIPE)
        p.communicate(text.encode("utf-8"))
        p.wait()
        time.sleep(0.1)
        subprocess.run([
            "osascript", "-e",
            'tell application "System Events" to keystroke "v" using command down'
        ])
