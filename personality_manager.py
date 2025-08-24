# personality_manager.py
# Loads the specified personality prompt to be used at runtime.

import os
from logging import Logger
from config import * # Assumes PERSONALITY_DIR is in your config

def construct_system_prompt(personality_name: str, logger: Logger) -> str:
    """
    Loads and returns the content of the specified personality file.
    The main system prompt is assumed to be baked into the Ollama model itself.
    """
    try:
        # Construct the full path to the personality file (e.g., "personalities/Graham.txt")
        personality_path = os.path.join(PERSONALITY_DIR, f"{personality_name}.txt")
        
        with open(personality_path, 'r', encoding='utf-8') as f:
            personality_prompt = f.read()
            
        return personality_prompt
        
    except FileNotFoundError:
        logger.critical(f"Personality file for '{personality_name}' not found at '{personality_path}'. Cannot proceed.")
        raise
    except Exception as e:
        logger.error(f"An unexpected error occurred while loading personality '{personality_name}': {e}")
        raise