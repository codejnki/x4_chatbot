# tts.py
# Reads text from standard input and speaks it using a TTS engine.

import sys
import pyttsx3

def main():
    """
    Initializes a TTS engine and speaks any text piped into
    its standard input.
    """
    try:
        engine = pyttsx3.init()
    except Exception as e:
        print(f"[TTS] Failed to initialize TTS engine: {e}", file=sys.stderr)
        print("[TTS] Please ensure you have a TTS engine like eSpeak installed.", file=sys.stderr)
        sys.exit(1)

    # You can customize the voice properties if you like
    # voices = engine.getProperty('voices')
    # engine.setProperty('voice', voices[1].id) # Example: changing to a female voice
    # engine.setProperty('rate', 150) # Speed of speech

    print("[TTS] Engine initialized. Ready to speak.", file=sys.stderr)

    try:
        # This loop will read lines from stdin as they come in.
        for line in sys.stdin:
            line = line.strip()
            if line:
                print(f"[TTS] Speaking: {line}", file=sys.stderr)
                engine.say(line)
                engine.runAndWait()
    except KeyboardInterrupt:
        print("\n[TTS] Shutting down.", file=sys.stderr)
    except Exception as e:
        print(f"[TTS] An unexpected error occurred: {e}", file=sys.stderr)

if __name__ == "__main__":
    main()