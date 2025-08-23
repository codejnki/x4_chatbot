# hos.py - Heuristic Operating System
# The central program that manages the AI personality, user interaction,
# and communication with the Ollama service.

import argparse
import sys

from personality_manager import construct_system_prompt
from ollama_client import get_completion
from os_interface import parse_and_execute

def main():
    """
    The main function to run the Heuristic Operating System.
    """
    parser = argparse.ArgumentParser(
        description="Heuristic Operating System for X4 Foundations AI Chatbot."
    )
    parser.add_argument(
        "-p", "--personality",
        type=str,
        required=True,
        help="The name of the personality file to load (e.g., 'x4_navigator')."
    )
    args = parser.parse_args()

    try:
        print(f"HOS: Booting with personality '{args.personality}'...")
        system_prompt = construct_system_prompt(args.personality)
        print("HOS: System prompt constructed successfully. System online.")
        print("="*50)
        print(f"HOS: Current time is Saturday, August 23, 2025 at 3:42 PM EDT.")
        print("You can now chat with the AI. Type 'exit' or 'quit' to end the session.")
        print("="*50)
    except FileNotFoundError:
        sys.exit(1)

    conversation_history = []

    try:
        while True:
            user_input = input("You: ")

            if user_input.lower() in ["exit", "quit"]:
                print("HOS: Shutting down. Goodbye.")
                break

            ai_response_text = get_completion(
                system_prompt,
                conversation_history,
                user_input
            )
            
            # The parse function now returns the clean text and a potential new prompt
            clean_response, new_prompt = parse_and_execute(ai_response_text)
            
            # If a new prompt was returned, a reload happened.
            if new_prompt:
                system_prompt = new_prompt
                # Let the user know the swap was successful in the console
                print("HOS: Personality reloaded successfully.")

            print(f"AI: {clean_response}")

            conversation_history.append({"role": "user", "content": user_input})
            conversation_history.append({"role": "assistant", "content": clean_response})

    except KeyboardInterrupt:
        print("\nHOS: Shutdown initiated by user. Goodbye.")
        sys.exit(0)
    except Exception as e:
        print(f"\nHOS: An unexpected error occurred: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()