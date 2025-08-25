# stt_debugger.py
# A standalone script to debug microphone input for speech recognition.

import speech_recognition as sr
import pyaudio
import sys
import argparse
import os

def main():
    """
    Listens for microphone input, saves the audio to a WAV file,
    and attempts to transcribe it.
    """
    parser = argparse.ArgumentParser(description="Speech-to-text debugging utility.")
    parser.add_argument(
        "-d", "--device-index", type=int, required=True,
        help="The index of the microphone device to use."
    )
    parser.add_argument(
        "-e", "--energy-threshold", type=int, default=300,
        help="Energy level for mic sensitivity. Higher values mean less sensitivity."
    )
    parser.add_argument(
        "-r", "--sample-rate", type=int, default=48000,
        help="The sample rate to use for the microphone. (e.g., 44100, 48000)"
    )
    parser.add_argument(
        "-c", "--chunk-size", type=int, default=1024,
        help="The chunk size (buffer size) for the microphone. (e.g., 256, 512, 1024)"
    )
    parser.add_argument(
        "-w", "--width", type=int, default=2,
        help="The sample width (in bytes) for the microphone. (e.g., 2 for 16-bit, 4 for 32-bit)"
    )
    args = parser.parse_args()

    recognizer = sr.Recognizer()
    recognizer.energy_threshold = args.energy_threshold
    recognizer.dynamic_energy_threshold = False

    # --- KEY CHANGE: Initialize microphone with all parameters in the constructor ---
    try:
        microphone = sr.Microphone(
            device_index=args.device_index,
            sample_rate=args.sample_rate,
            chunk_size=args.chunk_size
        )
    except AssertionError as e:
        print(f"[ERROR] Could not initialize microphone. Your device might not support the requested settings.", file=sys.stderr)
        print(f"       Original error: {e}", file=sys.stderr)
        sys.exit(1)


    print("--- STT Debugger ---", file=sys.stderr)
    print(f"Using device index: {args.device_index}", file=sys.stderr)
    print(f"Requested Sample Rate: {args.sample_rate}", file=sys.stderr)
    print(f"Requested Chunk Size: {args.chunk_size}", file=sys.stderr)
    print(f"Requested Sample Width: {args.width} bytes ({args.width*8}-bit)", file=sys.stderr)
    print(f"Energy Threshold: {recognizer.energy_threshold}", file=sys.stderr)
    print("--------------------", file=sys.stderr)
    print("Speak a short phrase. The script will record, save, and try to transcribe.", file=sys.stderr)

    while True:
        try:
            # The 'with' block now simply uses the pre-configured microphone object
            with microphone as source:
                print("\n[DEBUG] Listening...", file=sys.stderr)
                audio = recognizer.listen(source)

            wav_filename = "debug_audio.wav"
            with open(wav_filename, "wb") as f:
                # The get_wav_data() method handles the sample width conversion
                f.write(audio.get_wav_data(convert_rate=args.sample_rate, convert_width=args.width))
            print(f"[DEBUG] Audio saved to {os.path.abspath(wav_filename)}", file=sys.stderr)

            print("[DEBUG] Transcribing...", file=sys.stderr)
            text = recognizer.recognize_google(audio)
            print("--------------------", file=sys.stderr)
            print(f"SUCCESS! Transcribed Text: '{text}'")
            print("--------------------", file=sys.stderr)

        except sr.UnknownValueError:
            print("[DEBUG] ERROR: Could not understand audio. Listen to 'debug_audio.wav' to check the quality.", file=sys.stderr)
        except sr.RequestError as e:
            print(f"[DEBUG] API Error: {e}", file=sys.stderr)
            break
        except KeyboardInterrupt:
            print("\n[DEBUG] Shutting down.", file=sys.stderr)
            break
        except Exception as e:
            print(f"[DEBUG] An unexpected error occurred: {e}", file=sys.stderr)
            break


if __name__ == "__main__":
    main()