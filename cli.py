#!/usr/bin/env python3
"""
cli.py
------
Command-line speech-to-text tool.

Examples:
    # Transcribe an audio file
    python cli.py --file recording.mp3

    # Transcribe an audio file and save the result
    python cli.py --file recording.wav --output transcript.txt

    # Record from the microphone for up to 8 seconds and transcribe
    python cli.py --mic --duration 8

    # List available microphones
    python cli.py --list-mics

    # Transcribe in a different language (e.g. Hindi)
    python cli.py --file speech.wav --language hi-IN
"""

import argparse
import sys

from transcriber import (
    transcribe_file,
    transcribe_microphone,
    list_microphones,
    TranscriptionError,
)


def main():
    parser = argparse.ArgumentParser(
        description="Convert speech (from a file or microphone) into text."
    )
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--file", "-f", type=str, help="Path to an audio file to transcribe.")
    source.add_argument("--mic", "-m", action="store_true", help="Record audio from the microphone.")
    source.add_argument("--list-mics", action="store_true", help="List available microphone devices.")

    parser.add_argument("--duration", "-d", type=int, default=None,
                         help="Max seconds to record from mic (default: until a pause is detected).")
    parser.add_argument("--device-index", type=int, default=None,
                         help="Microphone device index (see --list-mics).")
    parser.add_argument("--engine", "-e", type=str, default="google", choices=["google", "sphinx"],
                         help="Speech recognition engine to use (default: google).")
    parser.add_argument("--language", "-l", type=str, default="en-US",
                         help="Language code, e.g. en-US, hi-IN, es-ES (default: en-US).")
    parser.add_argument("--output", "-o", type=str, default=None,
                         help="Path to save the transcribed text (optional).")

    args = parser.parse_args()

    if args.list_mics:
        mics = list_microphones()
        if not mics:
            print("No microphones found.")
        else:
            print("Available microphones:")
            for idx, name in mics:
                print(f"  [{idx}] {name}")
        return

    if not args.file and not args.mic:
        parser.print_help()
        sys.exit(1)

    try:
        if args.file:
            print(f"Transcribing file: {args.file} ...")
            text = transcribe_file(args.file, engine=args.engine, language=args.language)
        else:
            print("Listening... speak now.")
            text = transcribe_microphone(
                duration=args.duration,
                engine=args.engine,
                language=args.language,
                device_index=args.device_index,
            )

        print("\n--- Transcript ---")
        print(text)
        print("------------------")

        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(text)
            print(f"\nSaved transcript to {args.output}")

    except TranscriptionError as e:
        print(f"\nError: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nCancelled.")
        sys.exit(0)


if __name__ == "__main__":
    main()