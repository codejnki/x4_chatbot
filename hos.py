# hos.py - Heuristic Operating System
# A robust, single-loop application orchestrator.

import argparse
import sys
import logging
from queue import Queue, Empty

from prompt_toolkit import PromptSession

from config import *
from personality_manager import construct_system_prompt
from ollama_client import handle_conversation_turn
from scheduler import NudgeTimer # Updated import

def main():
    parser = argparse.ArgumentParser(description="Heuristic Operating System.")
    parser.add_argument("-p", "--personality", type=str, required=True, help="Initial personality.")
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable verbose debug logging.")
    args = parser.parse_args()

    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(level=log_level, format='%(asctime)s - HOS - %(levelname)s - %(message)s')
    logger = logging.getLogger(__name__)

    active_personality = args.personality
    
    prompt_queue = Queue()
    nudge_timer = NudgeTimer(prompt_queue, logger) # Use the new NudgeTimer
    
    session = PromptSession()

    logger.info(f"Booted with personality '{active_personality}'. System online.")
    print("="*50)
    print("You can now chat. Type 'exit' or press Ctrl+D to end.")
    print("="*50)
    
    conversation_history = []
    try:
        while True:
            prompt = None
            try:
                # Check for a nudge from the scheduler with a short timeout
                prompt = prompt_queue.get(block=True, timeout=0.1)
            except Empty:
                # If no nudge, prompt the user for input
                try:
                    user_input = session.prompt("You: ")
                    if user_input.lower() in ["exit", "quit"]:
                        logger.info("Shutdown command received.")
                        break
                    
                    # --- THIS IS THE KEY CHANGE ---
                    # Any user interaction resets the dead air timer.
                    nudge_timer.reset()
                    
                    prompt = {"type": "user", "content": user_input}
                except (KeyboardInterrupt, EOFError):
                    logger.info("Shutdown initiated by user (Ctrl+C/D).")
                    break
            
            if not prompt:
                continue

            if prompt["type"] == "system_nudge":
                logger.debug(f"Injecting system nudge: {prompt['content']}")
            
            system_prompt = construct_system_prompt(active_personality, logger)
            results = handle_conversation_turn(system_prompt, conversation_history, prompt["content"], logger)
            
            if results.new_personality:
                active_personality = results.new_personality
                conversation_history = []
                logger.info(f"Personality reloaded to '{active_personality}'. History cleared.")
                print(f"HOS: --- Personality has been reloaded to '{active_personality}'. ---")
            
            if results.clean_text:
                print(f"AI: {results.clean_text}")
            else:
                logger.info("AI returned an empty response.")
                print("(The AI processes the information but remains silent.)")

            conversation_history.append({"role": "user", "content": prompt["content"]})
            if results.clean_text:
                conversation_history.append({"role": "assistant", "content": results.clean_text})

    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}", exc_info=True)
    finally:
        nudge_timer.stop() # Cleanly stop the timer thread on exit
    
    print("\nHOS: Shutting down. Goodbye.")

if __name__ == "__main__":
    main()
