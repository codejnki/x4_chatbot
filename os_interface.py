# os_interface.py
# Parses AI responses for internal commands and executes them.

import re
import os
import json

# The directory where the AI can save its memory files.
MEMORY_DIR = "memory"

def parse_and_execute(response_text: str) -> tuple[str, str | None]:
    """
    Scans the AI's response for a command, executes it, and returns the clean text
    along with any newly generated system prompt (if a reload occurred).
    """
    command_pattern = r'\[OS_COMMAND:([A-Z_]+),\s*payload:({.*})\]'
    match = re.search(command_pattern, response_text, re.DOTALL)

    clean_text = re.sub(command_pattern, '', response_text).strip()
    new_system_prompt = None

    if match:
        command = match.group(1).strip()
        payload_str = match.group(2).strip()
        new_system_prompt = _execute_command(command, payload_str)

    return clean_text, new_system_prompt

def _execute_command(command: str, payload_str: str) -> str | None:
    """
    Internal function to execute a specific command.
    Returns a new system prompt string on successful reload, otherwise None.
    """
    # MOVED THE IMPORT HERE
    # By importing the function inside the one that uses it, we break the circular
    # dependency that happens when both modules are first loaded.
    from personality_manager import construct_system_prompt
    
    print(f"HOS: Executing command '{command}'...")
    try:
        payload = json.loads(payload_str)

        if command == "SAVE":
            os.makedirs(MEMORY_DIR, exist_ok=True)
            filename = payload.get("file")
            data = payload.get("data")
            if not filename or data is None:
                print("HOS Error: 'SAVE' command requires 'file' and 'data'.")
                return None
            
            file_path = os.path.join(MEMORY_DIR, filename)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4)
            print(f"HOS: Successfully saved data to '{file_path}'.")

        elif command == "RELOAD_PERSONALITY":
            new_personality_name = payload.get("name")
            if not new_personality_name:
                print("HOS Error: 'RELOAD_PERSONALITY' command requires 'name'.")
                return None
            
            try:
                print(f"HOS: Reloading personality to '{new_personality_name}'...")
                new_prompt = construct_system_prompt(new_personality_name)
                return new_prompt
            except FileNotFoundError:
                return None
        
        else:
            print(f"HOS Warning: Received unknown command '{command}'.")

    except json.JSONDecodeError:
        print(f"HOS Error: Could not decode JSON payload for '{command}'.")
    except Exception as e:
        print(f"HOS Error: An error occurred executing '{command}': {e}")
    
    return None