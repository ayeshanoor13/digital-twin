from math import gcd
import os
import re

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

import numpy as np
from scipy.signal import resample_poly
import sounddevice as sd
from faster_whisper import WhisperModel
import pyttsx3


def _resolve_input_device(preferred_index=14):
    devices = sd.query_devices()
    for idx, dev in enumerate(devices):
        if dev["max_input_channels"] > 0 and "microphone array 2" in dev["name"].lower():
            return idx
    for idx, dev in enumerate(devices):
        if dev["max_input_channels"] > 0 and "microphone array" in dev["name"].lower():
            return idx
    if 0 <= preferred_index < len(devices) and devices[preferred_index]["max_input_channels"] > 0:
        return preferred_index
    return None


class TwinVoice:
    def __init__(self, whisper_size="base.en", input_device=None, speech_rate=175):
        self.input_device = _resolve_input_device() if input_device is None else input_device
        if self.input_device is None:
            raise RuntimeError("No active microphone input device found.")

        dev = sd.query_devices(self.input_device)
        self.sample_rate = int(dev["default_samplerate"])
        self.channels = min(max(int(dev["max_input_channels"]), 1), 4)
        print(f"[debug] using input device [{self.input_device}]: {dev['name']} ({self.sample_rate} Hz, {self.channels} ch)")

        self.stt = WhisperModel(whisper_size, device="cpu", compute_type="int8")
        self.speech_rate = speech_rate
        self.voice_index = 0

    def set_voice(self, index=0):
        engine = pyttsx3.init()
        voices = engine.getProperty("voices")
        if 0 <= index < len(voices):
            self.voice_index = index
            print(f"Selected voice: {voices[index].name}")
        engine.stop()

    def list_voices(self):
        engine = pyttsx3.init()
        for i, v in enumerate(engine.getProperty("voices")):
            print(f"[{i}] {v.name}")
        engine.stop()

    def speak(self, text):
        engine = pyttsx3.init()
        voices = engine.getProperty("voices")
        if 0 <= self.voice_index < len(voices):
            engine.setProperty("voice", voices[self.voice_index].id)
        engine.setProperty("rate", self.speech_rate)
        engine.say(text)
        engine.runAndWait()
        engine.stop()

    def listen(self, seconds=5):
        print(f"Listening for {seconds}s...")
        audio = sd.rec(
            int(seconds * self.sample_rate),
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype="int16",
            device=self.input_device,
        )
        print("Speak now!")
        sd.wait()

        audio_float = audio.astype(np.float32) / 32768.0
        if audio_float.ndim > 1:
            audio_float = audio_float.mean(axis=1)

        # Normalize quiet clean speech into a comfortable range for Whisper
        peak = float(np.max(np.abs(audio_float)))
        print(f"[debug] raw mic peak: {peak:.4f}")
        if peak < 0.002:
            return ""
        audio_float = audio_float * (0.5 / peak)

        target_sr = 16000
        if self.sample_rate != target_sr:
            divisor = gcd(self.sample_rate, target_sr)
            audio_16k = resample_poly(
                audio_float,
                target_sr // divisor,
                self.sample_rate // divisor,
            ).astype(np.float32)
        else:
            audio_16k = audio_float

        segments, _ = self.stt.transcribe(
            audio_16k,
            beam_size=2,
            language="en",
            vad_filter=False,
            condition_on_previous_text=False,
            no_speech_threshold=0.6,
        )
        raw_text = " ".join(seg.text.strip() for seg in segments).strip()
        cleaned = re.sub(r"\b(\w+)(\s+\1\b){2,}", r"\1", raw_text, flags=re.IGNORECASE)
        return cleaned.strip()
