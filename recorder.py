import os
import threading
import wave
import tempfile
import pyaudio

CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000


class Recorder:
    def __init__(self):
        self.audio = pyaudio.PyAudio()
        self.stream = None
        self._lock = threading.Lock()
        self.frames = []

    def start(self):
        self.frames = []
        self.stream = self.audio.open(
            format=FORMAT,
            channels=CHANNELS,
            rate=RATE,
            input=True,
            frames_per_buffer=CHUNK,
            stream_callback=self._callback,
        )
        self.stream.start_stream()

    def _callback(self, in_data, frame_count, time_info, status):
        with self._lock:
            self.frames.append(in_data)
        return (None, pyaudio.paContinue)

    def stop(self):
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None
        leftovers = b"".join(self.frames)
        self.frames = []
        if leftovers:
            path = tempfile.mktemp(suffix=".wav", prefix="asr_")
            with wave.open(path, "wb") as wf:
                wf.setnchannels(CHANNELS)
                wf.setsampwidth(self.audio.get_sample_size(FORMAT))
                wf.setframerate(RATE)
                wf.writeframes(leftovers)
            return path
        return None

    def cleanup(self, path):
        if path and os.path.exists(path):
            os.remove(path)
