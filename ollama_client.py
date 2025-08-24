# ollama_client.py
# Manages the agentic loop and communication with the Ollama API.

import requests
import json
import os
from logging import Logger
from config import OLLAMA_URL, MODEL_NAME, MEMORY_DIR, NUM_GPU_LAYERS, OLLAMA_KEEP_ALIVE
from os_interface import parse_and_execute

def get_completion(messages: list, logger: Logger) -> str:
    """Sends a raw request to the Ollama API."""
    headers = {'Content-Type': 'application/json'}
    
    # Add the options dictionary to control hardware usage and keep_alive
    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "stream": False,
        "keep_alive": OLLAMA_KEEP_ALIVE, 
        "options": {
            "num_gpu": NUM_GPU_LAYERS
        }
    }
    
    try:
        response = requests.post(OLLAMA_URL, headers=headers, data=json.dumps(payload))
        response.raise_for_status()
        return response.json()['message']['content']
    except requests.exceptions.ConnectionError:
        logger.error("Connection Error: Could not connect to Ollama.")
        return "HOS Connection Error: Could not connect to Ollama."
    except requests.exceptions.RequestException as e:
        logger.error(f"API Error: {e}")
        return f"HOS API Error: {e}"

def handle_conversation_turn(system_prompt: str, history: list, user_input: str, logger: Logger):
    """
    Manages a single turn of the conversation, including the agentic loop.
    Returns the final AI response and a new personality name if a reload occurred.
    """
    messages = [{"role": "system", "content": system_prompt}] + history + [{"role": "user", "content": user_input}]
    
    ai_response_text = get_completion(messages, logger)
    command_results = parse_and_execute(ai_response_text, logger)

    # The logic for the second pass (loading files) remains the same,
    # as it's not relevant to the keep_alive change.
    if command_results.files_to_load:
        logger.info(f"AI requested files: {command_results.files_to_load}. Loading content...")
        loaded_content = ""
        for filename in command_results.files_to_load:
            file_path = os.path.join(MEMORY_DIR, filename)
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = json.load(f)
                    loaded_content += f"\n// CONTENT OF {filename} //\n{json.dumps(content, indent=4)}\n"
            except (IOError, json.JSONDecodeError) as e:
                logger.error(f"Could not load requested file '{filename}': {e}")
                loaded_content += f"\n// ERROR: Could not load {filename} //\n"
        
        second_pass_prompt = (
            f"Here is the data you requested.\n{loaded_content}\n"
            f"Based on this data, please answer my original question: '{user_input}'"
        )
        
        messages.append({"role": "assistant", "content": ai_response_text})
        messages.append({"role": "user", "content": second_pass_prompt})
        
        final_response_text = get_completion(messages, logger)
        final_command_results = parse_and_execute(final_response_text, logger)
        final_command_results.new_personality = final_command_results.new_personality or command_results.new_personality
        return final_command_results

    return command_results