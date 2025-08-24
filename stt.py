# stt.py
# Listens for audio from the microphone and transcribes it to text.

import speech_recognition as sr
import sys

def main():
    """
    Continuously listens for microphone input, transcribes it,
    and prints the resulting text to standard output.
    """
    recognizer = sr.Recognizer()
    microphone = sr.Microphone()

    # Adjust for ambient noise once at the start.
    with microphone as source:
        print("[STT] Calibrating for ambient noise... Please be quiet.", file=sys.stderr)
        recognizer.adjust_for_ambient_noise(source, duration=2)
        print("[STT] Calibration complete. You can now speak.", file=sys.stderr)

    while True:
        try:
            with microphone as source:
                # Listen for the first phrase and extract it into audio data
                audio = recognizer.listen(source)

            # Transcribe the audio to text
            print("[STT] Transcribing...", file=sys.stderr)
            text = recognizer.recognize_google(audio)

            # Print the transcribed text to standard output
            # This is the text that will be piped to hos.py
            print(text)
            
            # Flush the output to ensure it's sent immediately
            sys.stdout.flush()

        except sr.UnknownValueError:
            # This error means the recognizer didn't understand the audio.
            # We can just ignore it and wait for the next input.
            print("[STT] Could not understand audio. Please try again.", file=sys.stderr)
        except sr.RequestError as e:
            # This error is usually due to API issues (e.g., no internet).
            print(f"[STT] API Error: {e}", file=sys.stderr)
            break
        except KeyboardInterrupt:
            print("\n[STT] Shutting down.", file=sys.stderr)
            break

if __name__ == "__main__":
    main()