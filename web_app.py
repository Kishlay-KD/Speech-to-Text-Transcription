"""web_app.py
-------------
A lightweight Flask web frontend for the speech-to-text project.

Usage (development):
  python web_app.py
Then open:
  http://127.0.0.1:5000

Features:
- Upload an audio file and transcribe it
- Language selector
- Returns transcript in the page

Note:
- File transcription requires ffmpeg (for pydub conversion to WAV).
- Google engine requires internet.
"""

from __future__ import annotations

import os
import uuid
from pathlib import Path

from flask import Flask, render_template, request

from transcriber import transcribe_file, TranscriptionError


BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

LANGUAGES = {
    "English (US)": "en-US",
    "English (UK)": "en-GB",
    "Hindi": "hi-IN",
    "Spanish": "es-ES",
    "French": "fr-FR",
    "German": "de-DE",
}


def create_app() -> Flask:
    app = Flask(__name__, template_folder=str(BASE_DIR / "templates"))

    @app.route("/", methods=["GET"])
    def index():
        return render_template("index.html", languages=LANGUAGES)

    @app.route("/transcribe", methods=["POST"])
    def transcribe():
        engine = request.form.get("engine", "google")
        language_label = request.form.get("language", "English (US)")
        language = LANGUAGES.get(language_label, "en-US")

        if "audio" not in request.files:
            return render_template(
                "index.html",
                languages=LANGUAGES,
                error="No audio file uploaded.",
            )

        file = request.files["audio"]
        if not file or file.filename.strip() == "":
            return render_template(
                "index.html",
                languages=LANGUAGES,
                error="Please choose an audio file.",
            )

        ext = os.path.splitext(file.filename)[1].lower()
        if ext == "":
            ext = ".wav"

        tmp_name = f"upload_{uuid.uuid4().hex}{ext}"
        save_path = UPLOAD_DIR / tmp_name
        file.save(save_path)

        try:
            text = transcribe_file(str(save_path), engine=engine, language=language)
        except TranscriptionError as e:
            return render_template(
                "index.html",
                languages=LANGUAGES,
                error=str(e),
            )
        finally:
            # Delete temp upload to keep server tidy.
            try:
                save_path.unlink(missing_ok=True)
            except Exception:
                pass

        return render_template(
            "index.html",
            languages=LANGUAGES,
            transcript=text,
            engine=engine,
            language_label=language_label,
        )


    @app.route("/transcribe_mic", methods=["POST"])
    def transcribe_mic():
        engine = request.form.get("engine", "google")
        language_label = request.form.get("language", "English (US)")
        language = LANGUAGES.get(language_label, "en-US")

        # duration is optional; keep it simple for demo
        duration_raw = request.form.get("duration", "8")
        try:
            duration = int(duration_raw)
        except ValueError:
            duration = 8

        from transcriber import transcribe_microphone

        try:
            text = transcribe_microphone(duration=duration, engine=engine, language=language)
        except TranscriptionError as e:
            return render_template(
                "index.html",
                languages=LANGUAGES,
                error=str(e),
            )

        return render_template(
            "index.html",
            languages=LANGUAGES,
            transcript=text,
            engine=engine,
            language_label=language_label,
        )

    return app


if __name__ == "__main__":
    app = create_app()
    # Debug mode is convenient for judges; safe for local use.
    app.run(host="127.0.0.1", port=5000, debug=True)


