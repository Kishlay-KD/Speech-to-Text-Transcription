#!/usr/bin/env python3
"""
gui_app.py
----------
A simple, presentable desktop GUI for the Speech-to-Text tool, built with
Tkinter (ships with standard Python, no extra install needed for the UI
layer itself).

Features:
- "Upload Audio File" button -> pick a file and transcribe it
- "Record from Microphone" button -> record and transcribe live speech
- Language selector
- Scrollable transcript box
- "Save Transcript" and "Copy to Clipboard" buttons
- Status bar with progress feedback (runs transcription on a background
  thread so the UI never freezes)
"""

import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from transcriber import transcribe_file, transcribe_microphone, TranscriptionError

LANGUAGES = {
    "English (US)": "en-US",
    "English (UK)": "en-GB",
    "Hindi": "hi-IN",
    "Spanish": "es-ES",
    "French": "fr-FR",
    "German": "de-DE",
}


class SpeechToTextApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Speech-to-Text Transcription Tool")
        self.root.geometry("640x520")
        self.root.minsize(560, 440)

        self._build_ui()

    # ---------- UI construction ----------
    def _build_ui(self):
        pad = {"padx": 12, "pady": 8}

        header = tk.Label(
            self.root, text="🎙️ Speech-to-Text Transcription Tool",
            font=("Helvetica", 16, "bold")
        )
        header.pack(pady=(16, 4))

        subtitle = tk.Label(
            self.root,
            text="Upload an audio file or record from your microphone to get a text transcript.",
            font=("Helvetica", 10), fg="gray30"
        )
        subtitle.pack(pady=(0, 10))

        # Controls frame
        controls = tk.Frame(self.root)
        controls.pack(fill="x", **pad)

        self.upload_btn = tk.Button(
            controls, text="📁 Upload Audio File", width=22,
            command=self.on_upload_click
        )
        self.upload_btn.grid(row=0, column=0, padx=6)

        self.record_btn = tk.Button(
            controls, text="🎤 Record from Microphone", width=24,
            command=self.on_record_click
        )
        self.record_btn.grid(row=0, column=1, padx=6)

        lang_frame = tk.Frame(self.root)
        lang_frame.pack(fill="x", **pad)
        tk.Label(lang_frame, text="Language:").pack(side="left")
        self.language_var = tk.StringVar(value="English (US)")
        lang_dropdown = ttk.Combobox(
            lang_frame, textvariable=self.language_var,
            values=list(LANGUAGES.keys()), state="readonly", width=20
        )
        lang_dropdown.pack(side="left", padx=8)

        tk.Label(lang_frame, text="Mic duration (sec):").pack(side="left", padx=(20, 0))
        self.duration_var = tk.StringVar(value="6")
        tk.Entry(lang_frame, textvariable=self.duration_var, width=5).pack(side="left", padx=8)

        # Transcript box
        text_frame = tk.Frame(self.root)
        text_frame.pack(fill="both", expand=True, padx=12, pady=8)

        self.transcript_box = tk.Text(text_frame, wrap="word", font=("Helvetica", 11))
        scrollbar = tk.Scrollbar(text_frame, command=self.transcript_box.yview)
        self.transcript_box.configure(yscrollcommand=scrollbar.set)
        self.transcript_box.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Bottom buttons
        bottom = tk.Frame(self.root)
        bottom.pack(fill="x", padx=12, pady=(0, 8))
        tk.Button(bottom, text="💾 Save Transcript", command=self.save_transcript).pack(side="left")
        tk.Button(bottom, text="📋 Copy to Clipboard", command=self.copy_transcript).pack(side="left", padx=8)
        tk.Button(bottom, text="🗑 Clear", command=self.clear_transcript).pack(side="left")

        # Status bar
        self.status_var = tk.StringVar(value="Ready.")
        status_bar = tk.Label(
            self.root, textvariable=self.status_var, bd=1, relief="sunken",
            anchor="w", font=("Helvetica", 9)
        )
        status_bar.pack(fill="x", side="bottom")

    # ---------- Actions ----------
    def set_status(self, text):
        self.status_var.set(text)
        self.root.update_idletasks()

    def set_buttons_enabled(self, enabled: bool):
        state = "normal" if enabled else "disabled"
        self.upload_btn.config(state=state)
        self.record_btn.config(state=state)

    def on_upload_click(self):
        file_path = filedialog.askopenfilename(
            title="Select an audio file",
            filetypes=[("Audio files", "*.wav *.mp3 *.flac *.ogg *.m4a *.aac"), ("All files", "*.*")]
        )
        if not file_path:
            return
        self.set_buttons_enabled(False)
        self.set_status(f"Transcribing '{file_path}'...")
        threading.Thread(target=self._run_file_transcription, args=(file_path,), daemon=True).start()

    def on_record_click(self):
        try:
            duration = int(self.duration_var.get())
        except ValueError:
            messagebox.showerror("Invalid duration", "Please enter a whole number of seconds.")
            return
        self.set_buttons_enabled(False)
        self.set_status("Listening... speak now.")
        threading.Thread(target=self._run_mic_transcription, args=(duration,), daemon=True).start()

    def _run_file_transcription(self, file_path):
        lang_code = LANGUAGES[self.language_var.get()]
        try:
            text = transcribe_file(file_path, language=lang_code)
            self._append_transcript(text)
            self.set_status("Done. Transcript added below.")
        except TranscriptionError as e:
            self.set_status("Error during transcription.")
            messagebox.showerror("Transcription Error", str(e))
        finally:
            self.set_buttons_enabled(True)

    def _run_mic_transcription(self, duration):
        lang_code = LANGUAGES[self.language_var.get()]
        try:
            text = transcribe_microphone(duration=duration, language=lang_code)
            self._append_transcript(text)
            self.set_status("Done. Transcript added below.")
        except TranscriptionError as e:
            self.set_status("Error during transcription.")
            messagebox.showerror("Transcription Error", str(e))
        finally:
            self.set_buttons_enabled(True)

    def _append_transcript(self, text):
        self.transcript_box.insert("end", text.strip() + "\n\n")
        self.transcript_box.see("end")

    def save_transcript(self):
        content = self.transcript_box.get("1.0", "end").strip()
        if not content:
            messagebox.showinfo("Nothing to save", "The transcript is empty.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt")],
            title="Save transcript as..."
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            self.set_status(f"Saved to {path}")

    def copy_transcript(self):
        content = self.transcript_box.get("1.0", "end").strip()
        if not content:
            messagebox.showinfo("Nothing to copy", "The transcript is empty.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(content)
        self.set_status("Transcript copied to clipboard.")

    def clear_transcript(self):
        self.transcript_box.delete("1.0", "end")
        self.set_status("Cleared.")


def main():
    root = tk.Tk()
    app = SpeechToTextApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()