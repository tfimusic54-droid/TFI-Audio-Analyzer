import math
import threading
from collections import deque

import numpy as np
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.properties import NumericProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout

KV = """
<BandRow>:
    orientation: "vertical"
    size_hint_y: None
    height: "66dp"
    spacing: "4dp"
    Label:
        text: root.band_name + "   " + str(round(root.level * 100)) + "%"
        size_hint_y: None
        height: "24dp"
        halign: "left"
        text_size: self.size
    ProgressBar:
        max: 1
        value: root.level
        size_hint_y: None
        height: "18dp"

<MainUI>:
    orientation: "vertical"
    padding: "18dp"
    spacing: "12dp"
    Label:
        text: "TFI AUDIO ANALYZER"
        font_size: "23sp"
        bold: True
        size_hint_y: None
        height: "48dp"
    Label:
        text: root.status
        size_hint_y: None
        height: "32dp"
    BandRow:
        id: sub
        band_name: "SUB  •  20–120 Hz"
    BandRow:
        id: lowmid
        band_name: "LOW-MID  •  120–500 Hz"
    BandRow:
        id: highmid
        band_name: "HIGH-MID  •  500–4000 Hz"
    BandRow:
        id: treble
        band_name: "TREBLE  •  4–16 kHz"
    Label:
        id: beat
        text: root.beat_text
        font_size: "28sp"
        bold: True
        size_hint_y: None
        height: "58dp"
    Label:
        text: "ใช้ไมโครโฟนของโทรศัพท์ • ประมวลผลบนเครื่อง"
        font_size: "12sp"
        size_hint_y: None
        height: "28dp"
    Button:
        text: "เริ่มวิเคราะห์เสียง"
        size_hint_y: None
        height: "52dp"
        on_release: app.start_audio()
    Button:
        text: "หยุด"
        size_hint_y: None
        height: "48dp"
        on_release: app.stop_audio()
"""

class BandRow(BoxLayout):
    band_name = StringProperty("")
    level = NumericProperty(0.0)

class MainUI(BoxLayout):
    status = StringProperty("พร้อมใช้งาน — กดเริ่มเพื่ออนุญาตไมโครโฟน")
    beat_text = StringProperty("BEAT: —")

class RealTimeAudioAnalyzer:
    def __init__(self, sample_rate=44100, fft_size=2048, hop_size=512):
        self.sample_rate = sample_rate
        self.fft_size = fft_size
        self.hop_size = hop_size
        self.window = np.hanning(fft_size).astype(np.float64)
        self.buffer = np.zeros(fft_size, dtype=np.float64)
        self.energy_history = deque(maxlen=43)
        self.freqs = np.fft.rfftfreq(fft_size, d=1.0 / sample_rate)
        self.bands = {
            "SUB": (20.0, 120.0),
            "LOW-MID": (120.0, 500.0),
            "HIGH-MID": (500.0, 4000.0),
            "TREBLE": (4000.0, 16000.0),
        }
        self.band_masks = {
            name: (self.freqs >= lo) & (self.freqs < hi)
            for name, (lo, hi) in self.bands.items()
        }

    def push_samples(self, samples):
        samples = np.asarray(samples, dtype=np.float64)
        output = []
        idx = 0
        while idx + self.hop_size <= len(samples):
            chunk = samples[idx:idx + self.hop_size]
            idx += self.hop_size
            self.buffer[:-self.hop_size] = self.buffer[self.hop_size:]
            self.buffer[-self.hop_size:] = chunk

            spectrum = np.abs(np.fft.rfft(self.buffer * self.window)) / (self.fft_size / 2.0)
            energy = float(np.mean(chunk ** 2))
            average = float(np.mean(self.energy_history)) if self.energy_history else 1e-9
            beat = (
                len(self.energy_history) >= 10
                and energy > 2.0 * max(average, 1e-9)
                and energy > 0.00015
            )
            self.energy_history.append(energy)

            levels = {}
            for name, mask in self.band_masks.items():
                magnitude = float(np.mean(spectrum[mask])) if np.any(mask) else 0.0
                db = 20.0 * math.log10(max(magnitude, 1e-7))
                levels[name] = min(max((db + 80.0) / 80.0, 0.0), 1.0)
            output.append({"bands": levels, "beat": beat})
        return output

class MicReader:
    def __init__(self, callback):
        self.callback = callback
        self.running = False
        self.thread = None
        self.recorder = None

    def start(self):
        from jnius import autoclass, jarray
        AudioRecord = autoclass("android.media.AudioRecord")
        AudioSource = autoclass("android.media.MediaRecorder$AudioSource")
        AudioFormat = autoclass("android.media.AudioFormat")
        self.jarray = jarray
        self.sample_rate = 44100
        self.chunk_size = 1024
        min_bytes = AudioRecord.getMinBufferSize(
            self.sample_rate,
            AudioFormat.CHANNEL_IN_MONO,
            AudioFormat.ENCODING_PCM_16BIT
        )
        buffer_bytes = max(int(min_bytes), self.chunk_size * 4)
        self.recorder = AudioRecord(
            AudioSource.MIC,
            self.sample_rate,
            AudioFormat.CHANNEL_IN_MONO,
            AudioFormat.ENCODING_PCM_16BIT,
            buffer_bytes
        )
        if self.recorder.getState() != AudioRecord.STATE_INITIALIZED:
            raise RuntimeError("เริ่มต้นไมโครโฟนไม่สำเร็จ")
        self.recorder.startRecording()
        self.running = True
        self.thread = threading.Thread(target=self._read_loop, daemon=True)
        self.thread.start()

    def _read_loop(self):
        # Read signed 16-bit PCM samples from Android AudioRecord.
        while self.running:
            data = self.jarray('h')([0] * self.chunk_size)
            count = self.recorder.read(data, 0, self.chunk_size)
            if count > 0:
                samples = np.fromiter((data[i] for i in range(count)), dtype=np.int16)
                self.callback(samples.astype(np.float32) / 32768.0)

    def stop(self):
        self.running = False
        try:
            if self.recorder:
                self.recorder.stop()
                self.recorder.release()
        except Exception:
            pass
        self.recorder = None

class TfiAudioAnalyzerApp(App):
    def build(self):
        self.ui = Builder.load_string(KV)
        self.analyzer = RealTimeAudioAnalyzer()
        self.mic = None
        self.latest = None
        self.latest_lock = threading.Lock()
        Clock.schedule_interval(self.update_ui, 1.0 / 20.0)
        return self.ui

    def start_audio(self):
        try:
            from android.permissions import request_permissions, Permission
            request_permissions([Permission.RECORD_AUDIO], self._permission_result)
        except ImportError:
            self.ui.status = "ไมโครโฟนนี้ต้องทำงานบน Android APK"
        except Exception as exc:
            self.ui.status = "ขอสิทธิ์ไมค์ไม่สำเร็จ: " + str(exc)

    def _permission_result(self, permissions, grants):
        if not grants or not all(grants):
            self.ui.status = "ไม่ได้รับอนุญาตให้ใช้ไมโครโฟน"
            return
        self._launch_mic()

    def _launch_mic(self):
        self.stop_audio()
        self.analyzer = RealTimeAudioAnalyzer()
        try:
            self.mic = MicReader(self.on_samples)
            self.mic.start()
            self.ui.status = "กำลังฟังเสียงจากไมโครโฟน"
        except Exception as exc:
            self.ui.status = "เปิดไมค์ไม่สำเร็จ: " + str(exc)

    def on_samples(self, samples):
        frames = self.analyzer.push_samples(samples)
        if frames:
            with self.latest_lock:
                self.latest = frames[-1]

    def update_ui(self, _dt):
        with self.latest_lock:
            frame = self.latest
            self.latest = None
        if frame:
            bands = frame["bands"]
            self.ui.ids.sub.level = bands["SUB"]
            self.ui.ids.lowmid.level = bands["LOW-MID"]
            self.ui.ids.highmid.level = bands["HIGH-MID"]
            self.ui.ids.treble.level = bands["TREBLE"]
            self.ui.beat_text = "BEAT!" if frame["beat"] else "BEAT: —"

    def stop_audio(self):
        if self.mic:
            self.mic.stop()
            self.mic = None
        if hasattr(self, "ui") and self.ui:
            self.ui.status = "หยุดวิเคราะห์แล้ว"

    def on_stop(self):
        self.stop_audio()

if __name__ == "__main__":
    TfiAudioAnalyzerApp().run()
