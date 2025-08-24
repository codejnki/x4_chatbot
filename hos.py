# hos.py - Heuristic Operating System
# An event-driven application orchestrator with session logging.

import argparse
import sys
import logging
import threading
import os
from queue import Queue
from datetime import datetime

from prompt_toolkit import PromptSession
from prompt_toolkit.patch_stdout import patch_stdout

from config import *
from personality_manager import construct_system_prompt
from ollama_client import handle_conversation_turn
from scheduler import NudgeTimer

def user_input_thread(prompt_queue: Queue, session: PromptSession, stop_event: threading.Event):
    """A dedicated thread to handle blocking user input."""
    logger = logging.getLogger(__name__)
    while not stop_event.is_set():
        try:
            user_input = session.prompt("You: ")
            if user_input.lower() in ["exit", "quit"]:
                logger.info("Shutdown command received from user.")
                prompt_queue.put({"type": "shutdown"})
                break
            prompt_queue.put({"type": "user", "content": user_input})
        except (KeyboardInterrupt, EOFError):
            logger.info("Shutdown initiated by user (Ctrl+C/D).")
            prompt_queue.put({"type": "shutdown"})
            break

def main():
    parser = argparse.ArgumentParser(description="Heuristic Operating System.")
    parser.add_argument("-p", "--personality", type=str, required=True, help="Initial personality.")
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable verbose debug logging.")
    args = parser.parse_args()

    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(level=log_level, format='%(asctime)s - HOS - %(levelname)s - %(message)s')
    logger = logging.getLogger(__name__)

    session_start_time = datetime.now().strftime("%Y%m%d-%H%M%S")
    active_personality = args.personality
    
    # --- REFACTOR: Open log file for real-time appending ---
    log_file_handle = None
    try:
        log_filename = f"{active_personality}-{session_start_time}-output.log"
        log_filepath = os.path.join(PERSONALITY_DIR, log_filename)
        # Open in 'w' mode to create a new log for each session
        log_file_handle = open(log_filepath, 'w', encoding='utf-8')
        logger.info(f"Conversation log will be saved to '{log_filepath}'")
    except IOError as e:
        logger.error(f"Fatal: Could not open log file '{log_filepath}' for writing: {e}")
        # If we can't open the log file, we should not proceed.
        return

    prompt_queue = Queue()
    nudge_timer = NudgeTimer(prompt_queue, logger)
    
    session = PromptSession()
    stop_event = threading.Event()

    input_thread = threading.Thread(target=user_input_thread, args=(prompt_queue, session, stop_event), daemon=True)
    input_thread.start()

    logger.info(f"Booted with personality '{active_personality}'. System online.")
    print("="*50)
    print("You can now chat. Type 'exit' or press Ctrl+D to end.")
    print("="*50)
    
    conversation_history = []
    try:
        with patch_stdout():
            while True:
                prompt = prompt_queue.get()

                if prompt.get("type") == "shutdown":
                    break

                if prompt["type"] == "user":
                    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    # --- REFACTOR: Write user input directly to file ---
                    log_file_handle.write(f"[{timestamp}] You: {prompt['content']}\n")
                    nudge_timer.reset()

                history_for_turn = conversation_history
                if prompt["type"] == "system_nudge":
                    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    logger.debug(f"Injecting system nudge with cleared history: {prompt['content']}")
                    # --- REFACTOR: Write system nudge directly to file ---
                    log_file_handle.write(f"[{timestamp}] HOS: [System Nudge]\n")
                    history_for_turn = []

                system_prompt = construct_system_prompt(active_personality, logger)
                results = handle_conversation_turn(system_prompt, history_for_turn, prompt["content"], logger)
                
                if results.new_personality:
                    active_personality = results.new_personality
                    conversation_history = []
                    logger.info(f"Personality reloaded to '{active_personality}'. History cleared.")
                    print(f"HOS: --- Personality has been reloaded to '{active_personality}'. ---")
                
                if results.clean_text:
                    print(f"AI: {results.clean_text}")
                    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    # --- REFACTOR: Write AI response directly to file ---
                    log_file_handle.write(f"[{timestamp}] AI: {results.clean_text}\n")
                
                conversation_history.append({"role": "user", "content": prompt["content"]})
                if results.clean_text:
                    conversation_history.append({"role": "assistant", "content": results.clean_text})

    except Exception as e:
        logger.error(f"An unexpected error occurred in the main loop: {e}", exc_info=True)
    finally:
        stop_event.set()
        nudge_timer.stop()
        
        # --- REFACTOR: Close the log file handle ---
        if log_file_handle:
            log_file_handle.close()
            logger.info("Conversation log file closed.")

    logger.info("HOS Shutting down. Goodbye.")
    print("\nHOS: Shutting down. Goodbye.")

if __name__ == "__main__":
    main()