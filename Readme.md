# 🎙️ Speech-to-Text Transcription Tool

A simple, working Python project that converts audio recordings (or live
microphone input) into text, using the [`SpeechRecognition`](https://pypi.org/project/SpeechRecognition/)
library. Comes with **both** a desktop GUI and a command-line interface.

---

## Features

- 📁 Transcribe existing audio files — WAV, MP3, FLAC, OGG, M4A, AAC, etc.
- 🎤 Record directly from your microphone and transcribe live speech
- 🌐 Multiple language support (English, Hindi, Spanish, French, German, ...)
- 💾 Save transcripts to `.txt` files, or copy to clipboard
- 🖥️ Presentable Tkinter GUI (no extra UI framework needed)
- ⌨️ Scriptable command-line tool for automation/batch use
- 🔌 Pluggable engine: Google Web Speech API (online, free, default) or
  CMU Sphinx (fully offline, no internet required)

---

## Project Structure

```
speech-to-text-project/
├── transcriber.py     # Core reusable transcription engine
├── cli.py              # Command-line interface
├── gui_app.py           # Tkinter desktop GUI
├── requirements.txt     # Python dependencies
└── README.md             # This file
```

---

## Setup

### 1. Install system dependency: ffmpeg
`pydub` (used to convert non-WAV audio to WAV) needs `ffmpeg` installed on your system.

- **Ubuntu/Debian:** `sudo apt install ffmpeg`
- **macOS (Homebrew):** `brew install ffmpeg`
- **Windows:** Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add it to your PATH.

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

> **Note on PyAudio (needed for microphone input):**
> - Windows/macOS: `pip install pyaudio` usually works directly.
> - Ubuntu/Debian, if it fails to build: `sudo apt install portaudio19-dev` then retry.
> - If you only need file transcription (no microphone), you can skip PyAudio entirely.

### 3. (Optional) Offline recognition with Sphinx
If you want transcription that works **without internet**, also install:
```bash
pip install pocketsphinx
```
Then pass `--engine sphinx` (CLI) or note that offline accuracy is lower than Google's engine.

---

## Usage

### Option A — Desktop GUI (recommended for demos)

```bash
python gui_app.py
```

### Option D — Web frontend (Flask)

```bash
python web_app.py
```
Open in a browser:
- http://127.0.0.1:5000



1. Click **Transcribe file** after uploading an audio file.
2. (Optional) Click **Start Mic** for live microphone transcription on the same machine running the server.
3. Pick your language and engine from the dropdowns.
4. The transcript appears in the text box.

### Option B — Command Line


```bash
# Transcribe an audio file
python cli.py --file recording.mp3

# Transcribe and save the result to a text file
python cli.py --file recording.wav --output transcript.txt

# Record from the microphone for up to 8 seconds
python cli.py --mic --duration 8

# List available microphones on your machine
python cli.py --list-mics

# Transcribe in Hindi
python cli.py --file speech.wav --language hi-IN

# Use the fully offline Sphinx engine
python cli.py --file recording.wav --engine sphinx
```

Run `python cli.py --help` to see all options.

### Option C — Use it in your own Python code

```python
from transcriber import transcribe_file, transcribe_microphone

text = transcribe_file("my_audio.mp3")
print(text)

text = transcribe_microphone(duration=5)
print(text)
```

---

## How It Works

1. **Input audio** is loaded either from a file or directly from the microphone.
2. If it isn't already WAV format, `pydub` (backed by `ffmpeg`) converts it to WAV,
   since the recognizer needs raw PCM audio.
3. `speech_recognition`'s `Recognizer` reads the WAV data and sends it to the chosen
   recognition **engine**:
   - `google` — Google's free Web Speech API (requires internet, no API key needed
     for light/personal use).
   - `sphinx` — CMU Sphinx, runs fully offline on your machine.
4. The recognized text is returned as a plain Python string, ready to display, save,
   or pipe into another program.

---

## Troubleshooting

| Problem | Likely Fix |
|---|---|
| `Could not understand the audio` | Audio may be too quiet, noisy, or silent. Try a clearer recording. |
| `Could not reach the speech recognition service` | Check your internet connection (Google engine requires it), or switch to `--engine sphinx`. |
| `PyAudio` fails to install | Install `portaudio19-dev` (Linux) first, or skip mic features and use file transcription only. |
| `ffmpeg` errors when loading MP3/M4A files | Make sure `ffmpeg` is installed and available on your system PATH. |
| No microphone detected | Run `python cli.py --list-mics` to see what your OS can find; check OS privacy/mic permissions. |

---

## Possible Extensions

- Swap in OpenAI Whisper (`openai-whisper`) for higher-accuracy offline transcription.
- Add real-time streaming transcription (chunked mic input transcribed continuously).
- Add speaker diarization ("who said what") for multi-speaker recordings.
- Package the GUI into a standalone executable with PyInstaller.

---

Built as a demonstration project for speech-to-text transcription using Python.