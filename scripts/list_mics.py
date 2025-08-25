# list_mics.py
# A simple utility to list all available microphone devices and their index.

import speech_recognition as sr

def list_microphones():
    """
    Prints a list of all available microphone names and their device index.
    """
    print("--- Available Microphone Devices ---")
    for index, name in enumerate(sr.Microphone.list_microphone_names()):
        print(f'Index: {index}, Name: "{name}"')
    print("------------------------------------")
    print("\nFind your microphone in the list and use its 'Index' number.")

if __name__ == "__main__":
    list_microphones()
