# Offline Voice-Enabled AI Digital Twin

A modular, privacy-preserving desktop AI assistant built in Python that supports text chat, push-to-talk offline voice interactions, local speech-to-text transcription, SQLite conversational memory, spoken responses, and a live in-terminal status HUD.

## Architecture
- **`main.py`** — Interactive CLI loop handling user commands (`/v`, `/tts`, `/voices`, `/reset`) and state transitions.
- **`brain.py`** — Conversational reasoning engine powered by a local LLM (`qwen2.5:1.5b` via Ollama) with persistent SQLite memory (`memory.db`).
- **`voice.py`** — End-to-end audio capture (`sounddevice`), signal conditioning (`NumPy`/`SciPy`), local speech-to-text (`faster-whisper`), and offline TTS (`pyttsx3`).
- **`avatar.py`** — Lightweight, single-window terminal HUD (`rich`) displaying live visual states (`IDLE`, `LISTENING`, `THINKING`, `SPEAKING`).

## Key Engineering Highlights
- **Audio Signal Conditioning:** Resolves Windows multi-channel microphone routing mismatches, resamples raw 48 kHz audio down to 16 kHz via `scipy.signal.resample_poly`, and normalizes amplitude for reliable speech capture.
- **Multi-Turn TTS & Loop Stability:** Filters repetitive transcription artifacts in `faster-whisper` and manages per-turn Windows SAPI5 `pyttsx3` engine lifecycles to prevent event-loop lockups across microphone/speaker handoffs.
- **Privacy-First Local Execution:** Runs speech recognition, LLM inference, memory storage, and voice synthesis 100% locally without streaming audio to external cloud APIs.

## Setup & Usage
```bash
pip install faster-whisper pyttsx3 numpy scipy sounddevice rich requests
ollama pull qwen2.5:1.5b
python main.py
```

### Interactive Commands
- `/v` — Record a 5-second push-to-talk voice turn
- `/tts` — Toggle spoken voice responses on/off
- `/voices` — List or switch local system TTS voices
- `/reset` — Clear SQLite conversation history
- `exit` — Quit the application
