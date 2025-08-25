# stt.py
# Listens for audio from a specified microphone and transcribes it to text.

import speech_recognition as sr
import sys
import argparse

def main():
    """
    Continuously listens for microphone input, transcribes it,
    and prints the resulting text to standard output.
    """
    parser = argparse.ArgumentParser(description="Speech-to-text utility.")
    parser.add_argument(
        "-d", "--device-index", type=int, default=None,
        help="The index of the microphone device to use. Run list_mics.py to see available devices."
    )
    args = parser.parse_args()

    recognizer = sr.Recognizer()
    
    try:
        microphone = sr.Microphone(device_index=args.device_index)
    except Exception as e:
        print(f"[STT] Error initializing microphone: {e}", file=sys.stderr)
        print("[STT] Please run list_mics.py to ensure you have a valid microphone and index.", file=sys.stderr)
        sys.exit(1)


    # Adjust for ambient noise once at the start.
    with microphone as source:
        print(f"[STT] Using microphone index {args.device_index if args.device_index is not None else 'default'}.", file=sys.stderr)
        print("[STT] Calibrating for ambient noise... Please be quiet.", file=sys.stderr)
        try:
            recognizer.adjust_for_ambient_noise(source, duration=2)
        except Exception as e:
            print(f"[STT] Error during calibration: {e}", file=sys.stderr)
            return
        print("[STT] Calibration complete. You can now speak.", file=sys.stderr)

    while True:
        try:
            with microphone as source:
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=15)

            print("[STT] Transcribing...", file=sys.stderr)
            text = recognizer.recognize_google(audio)

            print(text)
            sys.stdout.flush()

        except sr.WaitTimeoutError:
            print("[STT] No speech detected, listening again...", file=sys.stderr)
            continue
        except sr.UnknownValueError:
            print("[STT] Could not understand audio. Please try again.", file=sys.stderr)
        except sr.RequestError as e:
            print(f"[STT] API Error: {e}", file=sys.stderr)
            break
        except KeyboardInterrupt:
            print("\n[STT] Shutting down.", file=sys.stderr)
            break
        except Exception as e:
            print(f"[STT] An unexpected error occurred: {e}", file=sys.stderr)
            break

if __name__ == "__main__":
    main()