# personality_manager.py
# Handles loading and combining OS instructions, long-term memory, and a dynamic AI personality.

import os
import json

# To avoid defining the memory directory path in two places,
# we import it from the module that already has it.
from os_interface import MEMORY_DIR

# Constants for file locations
PERSONALITY_DIR = "personalities"
OS_INSTRUCTIONS_FILE = "os_instructions.txt"

def _load_memory_context() -> str:
    """
    Scans the memory directory, loads all .json files, and formats them into a single string.
    This string is injected into the system prompt to give the AI long-term memory.
    """
    memory_context_parts = []
    
    # Check if the memory directory exists. If not, there's no memory to load.
    if not os.path.exists(MEMORY_DIR):
        return ""

    # Loop through each file in the memory directory
    for filename in os.listdir(MEMORY_DIR):
        if filename.endswith(".json"):
            file_path = os.path.join(MEMORY_DIR, filename)
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Pretty-print the JSON data with indentation for readability
                    formatted_json = json.dumps(data, indent=4)
                    # Create a distinct block for each memory file
                    memory_context_parts.append(f"//-- MEMORY FILE: {filename} --//\n{formatted_json}")
            except json.JSONDecodeError:
                print(f"HOS Warning: Could not decode JSON from memory file '{filename}'. Skipping.")
            except Exception as e:
                print(f"HOS Warning: Could not read memory file '{filename}'. Error: {e}. Skipping.")
    
    if not memory_context_parts:
        return ""

    # Join all the memory parts into a single string block
    full_memory_context = "\n\n".join(memory_context_parts)
    return (
        f"// LONG-TERM MEMORY STATE //\n\n"
        f"{full_memory_context}\n\n"
        f"----------------------------------"
    )

def construct_system_prompt(personality_name: str) -> str:
    """
    Constructs the full system prompt by combining OS instructions, loaded memory,
    and a specific personality file.
    """
    try:
        # Step 1: Load the universal OS instructions
        with open(OS_INSTRUCTIONS_FILE, 'r', encoding='utf-8') as f:
            os_instructions = f.read()
    except FileNotFoundError:
        print(f"HOS Critical Error: The core instruction file '{OS_INSTRUCTIONS_FILE}' was not found.")
        raise

    try:
        # Step 2: Load the specific personality file
        personality_path = os.path.join(PERSONALITY_DIR, f"{personality_name}.txt")
        with open(personality_path, 'r', encoding='utf-8') as f:
            personality_prompt = f.read()
    except FileNotFoundError:
        print(f"HOS Error: Personality file for '{personality_name}' not found at '{personality_path}'.")
        raise

    # Step 3: Load the long-term memory context
    memory_context = _load_memory_context()

    # Step 4: Combine everything into a single, comprehensive prompt
    full_prompt = (
        f"{os_instructions}\n"
        f"----------------------------------\n"
        f"{memory_context}\n"
        f"// CURRENT PERSONALITY PROFILE //\n\n"
        f"{personality_prompt}"
    )

    return full_prompt