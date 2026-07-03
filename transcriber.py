"""
transcriber.py
--------------
Core speech-to-text engine used by both the CLI and GUI tools.

Uses the `speech_recognition` library, which wraps several backend
engines (Google Web Speech API, Sphinx, Whisper, etc). By default we
use Google's free Web Speech API, which requires an internet
connection but no API key for light usage.

Supports:
- Transcribing existing audio files (wav, mp3, flac, ogg, m4a, ...)
- Transcribing live audio recorded from a microphone
- Automatically converting non-WAV formats using pydub + ffmpeg
"""

import os
import tempfile
import speech_recognition as sr
from pydub import AudioSegment


SUPPORTED_ENGINES = ["google", "sphinx"]


class TranscriptionError(Exception):
    """Raised when transcription fails for a known, user-facing reason."""
    pass


def _convert_to_wav(input_path: str) -> str:
    """
    Convert an arbitrary audio file to a temporary WAV file that the
    speech_recognition library can read. Returns the path to the WAV file.
    If the input is already a WAV file, returns the original path unchanged.
    """
    ext = os.path.splitext(input_path)[1].lower()
    if ext == ".wav":
        return input_path

    try:
        audio = AudioSegment.from_file(input_path)
    except Exception as e:
        raise TranscriptionError(
            f"Could not read audio file '{input_path}'. Make sure ffmpeg is "
            f"installed and the file format is supported. Details: {e}"
        )

    tmp_fd, tmp_path = tempfile.mkstemp(suffix=".wav")
    os.close(tmp_fd)
    audio.export(tmp_path, format="wav")
    return tmp_path


def transcribe_file(file_path: str, engine: str = "google", language: str = "en-US") -> str:
    """
    Transcribe an audio file on disk into text.

    Args:
        file_path: path to the audio file (wav/mp3/flac/ogg/m4a/etc.)
        engine: which recognition backend to use ("google" or "sphinx")
        language: BCP-47 language code (e.g. "en-US", "hi-IN", "es-ES")

    Returns:
        The transcribed text as a string.
    """
    if not os.path.exists(file_path):
        raise TranscriptionError(f"File not found: {file_path}")

    wav_path = _convert_to_wav(file_path)
    recognizer = sr.Recognizer()

    try:
        with sr.AudioFile(wav_path) as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio_data = recognizer.record(source)
    finally:
        # Clean up temp file if we created one
        if wav_path != file_path and os.path.exists(wav_path):
            os.remove(wav_path)

    return _recognize(recognizer, audio_data, engine, language)


def transcribe_microphone(duration: int = None, engine: str = "google",
                           language: str = "en-US", device_index: int = None) -> str:
    """
    Record audio from the default (or specified) microphone and transcribe it.

    Args:
        duration: max seconds to listen for (None = listen until natural pause)
        engine: which recognition backend to use ("google" or "sphinx")
        language: BCP-47 language code
        device_index: optional microphone device index (see list_microphones())

    Returns:
        The transcribed text as a string.
    """
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone(device_index=device_index) as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio_data = recognizer.listen(source, timeout=10, phrase_time_limit=duration)
    except (OSError, AttributeError) as e:
        raise TranscriptionError(
            "No microphone detected or accessible. Make sure PyAudio is "
            f"installed and a microphone is connected. Details: {e}"
        )

    return _recognize(recognizer, audio_data, engine, language)


def _recognize(recognizer: sr.Recognizer, audio_data: sr.AudioData,
                engine: str, language: str) -> str:
    """Dispatch to the chosen recognition engine and normalize errors."""
    try:
        if engine == "google":
            return recognizer.recognize_google(audio_data, language=language)
        elif engine == "sphinx":
            return recognizer.recognize_sphinx(audio_data, language=language)
        else:
            raise TranscriptionError(
                f"Unknown engine '{engine}'. Choose from {SUPPORTED_ENGINES}."
            )
    except sr.UnknownValueError:
        raise TranscriptionError("Could not understand the audio (silence or unclear speech).")
    except sr.RequestError as e:
        raise TranscriptionError(
            f"Could not reach the speech recognition service. Check your "
            f"internet connection. Details: {e}"
        )


def list_microphones():
    """Return a list of (index, name) tuples for available microphones."""
    try:
        return list(enumerate(sr.Microphone.list_microphone_names()))
    except (AttributeError, OSError) as e:
        raise TranscriptionError(
            "No microphone support found. Make sure PyAudio is installed "
            f"(pip install pyaudio) and that a microphone/audio device is "
            f"available on this machine. Details: {e}"
        )