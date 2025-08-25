# hos.py - Heuristic Operating System
# An event-driven application orchestrator with session logging.

import argparse
import sys
import logging
import threading
import os
from queue import Queue
from datetime import datetime
import contextlib

# Conditional import for prompt_toolkit
if sys.stdout.isatty():
    from prompt_toolkit import PromptSession
    from prompt_toolkit.patch_stdout import patch_stdout

from config import *
from personality_manager import construct_system_prompt
from ollama_client import handle_conversation_turn
from scheduler import NudgeTimer

def user_input_thread_interactive(prompt_queue: Queue, session: 'PromptSession', stop_event: threading.Event):
    """A dedicated thread to handle blocking user input in an interactive session."""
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

def user_input_thread_piped(prompt_queue: Queue, stop_event: threading.Event):
    """A dedicated thread to handle piped input from stdin."""
    logger = logging.getLogger(__name__)
    for line in sys.stdin:
        if stop_event.is_set():
            break
        user_input = line.strip()
        if user_input:
            if user_input.lower() in ["exit", "quit"]:
                logger.info("Shutdown command received from pipe.")
                prompt_queue.put({"type": "shutdown"})
                break
            prompt_queue.put({"type": "user", "content": user_input})

def main():
    parser = argparse.ArgumentParser(description="Heuristic Operating System.")
    parser.add_argument("-p", "--personality", type=str, required=True, help="Initial personality.")
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable verbose debug logging.")
    args = parser.parse_args()

    # --- REFACTOR: Log to stderr to avoid interfering with stdout pipe ---
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(level=log_level, format='%(asctime)s - HOS - %(levelname)s - %(message)s', stream=sys.stderr)
    logger = logging.getLogger(__name__)

    session_start_time = datetime.now().strftime("%Y%m%d-%H%M%S")
    active_personality = args.personality
    log_file_handle = None
    try:
        log_filename = f"{active_personality}-{session_start_time}-output.log"
        log_filepath = os.path.join(PERSONALITY_DIR, log_filename)
        log_file_handle = open(log_filepath, 'w', encoding='utf-8')
        logger.info(f"Conversation log will be saved to '{log_filepath}'")
    except IOError as e:
        logger.error(f"Fatal: Could not open log file '{log_filepath}' for writing: {e}")
        return

    prompt_queue = Queue()
    nudge_timer = NudgeTimer(prompt_queue, logger)
    stop_event = threading.Event()

    # --- REFACTOR: Check if running in an interactive terminal ---
    is_interactive = sys.stdout.isatty()

    if is_interactive:
        logger.info("Running in interactive mode.")
        session = PromptSession()
        input_thread = threading.Thread(target=user_input_thread_interactive, args=(prompt_queue, session, stop_event), daemon=True)
    else:
        logger.info("Running in piped mode.")
        input_thread = threading.Thread(target=user_input_thread_piped, args=(prompt_queue, stop_event), daemon=True)
    
    input_thread.start()

    if is_interactive:
        print("="*50, file=sys.stderr)
        print("You can now chat. Type 'exit' or press Ctrl+D to end.", file=sys.stderr)
        print("="*50, file=sys.stderr)
    
    conversation_history = []
    try:
        # Use a real context manager in interactive mode, or a dummy one in piped mode
        main_loop_context = patch_stdout() if is_interactive else contextlib.nullcontext()
        with main_loop_context:
            while True:
                prompt = prompt_queue.get()

                if prompt.get("type") == "shutdown":
                    break

                if prompt["type"] == "user":
                    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    log_file_handle.write(f"[{timestamp}] You: {prompt['content']}\n")
                    log_file_handle.flush() # Ensure it's written immediately
                    nudge_timer.reset()

                history_for_turn = conversation_history
                if prompt["type"] == "system_nudge":
                    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    logger.debug(f"Injecting system nudge with cleared history: {prompt['content']}")
                    log_file_handle.write(f"[{timestamp}] HOS: [System Nudge]\n")
                    log_file_handle.flush()
                    history_for_turn = []

                system_prompt = construct_system_prompt(active_personality, logger)
                results = handle_conversation_turn(system_prompt, history_for_turn, prompt["content"], logger)
                
                if results.new_personality:
                    active_personality = results.new_personality
                    conversation_history = []
                    logger.info(f"Personality reloaded to '{active_personality}'. History cleared.")
                    print(f"HOS: --- Personality has been reloaded to '{active_personality}'. ---", file=sys.stderr)
                
                if results.clean_text:
                    # --- REFACTOR: Print AI output to stdout for the pipe ---
                    print(results.clean_text)
                    sys.stdout.flush() # Ensure it's sent immediately
                    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    log_file_handle.write(f"[{timestamp}] AI: {results.clean_text}\n")
                    log_file_handle.flush()
                
                conversation_history.append({"role": "user", "content": prompt["content"]})
                if results.clean_text:
                    conversation_history.append({"role": "assistant", "content": results.clean_text})

    except Exception as e:
        logger.error(f"An unexpected error occurred in the main loop: {e}", exc_info=True)
    finally:
        stop_event.set()
        # Add a small delay to allow the input thread to see the stop event
        input_thread.join(timeout=0.1)
        nudge_timer.stop()
        if log_file_handle:
            log_file_handle.close()
            logger.info("Conversation log file closed.")

    logger.info("HOS Shutting down. Goodbye.")
    if is_interactive:
        print("\nHOS: Shutting down. Goodbye.", file=sys.stderr)


if __name__ == "__main__":
    main()