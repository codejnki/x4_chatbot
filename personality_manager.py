# personality_manager.py
# Loads and combines all context files into a single system prompt.

import os
import json
import time
from logging import Logger
from config import *

def _get_active_jobs(logger: Logger) -> str:
    """Loads and formats the list of scheduled jobs."""
    if not os.path.exists(SCHEDULER_JOBS_FILE):
        return "// ACTIVE SCHEDULED JOBS //\n\nNo jobs are currently scheduled."
    try:
        with open(SCHEDULER_JOBS_FILE, 'r', encoding='utf-8') as f:
            jobs = json.load(f)
        if not jobs:
            return "// ACTIVE SCHEDULED JOBS //\n\nNo jobs are currently scheduled."
        
        for job in jobs:
            if job.get('type') == 'TIMER':
                created_at = job.get('created_at', 0)
                duration = job.get('duration_seconds', 0)
                expires_at = created_at + duration
                time_left = max(0, expires_at - time.time())
                job['status'] = f"Ready in {int(time_left // 60)} minutes" if time_left > 0 else "Ready Now"

        return f"// ACTIVE SCHEDULED JOBS //\n\n{json.dumps(jobs, indent=4)}"
    except (IOError, json.JSONDecodeError) as e:
        logger.error(f"Error loading scheduler jobs: {e}")
        return f"// ACTIVE SCHEDULED JOBS //\n\nError loading jobs."

def _get_memory_index(logger: Logger) -> str:
    """Loads the memory index from its JSON file."""
    if not os.path.exists(MEMORY_INDEX_FILE):
        return "// LONG-TERM MEMORY STATE //\n\nMemory Index is empty."
    try:
        with open(MEMORY_INDEX_FILE, 'r', encoding='utf-8') as f:
            index_data = json.load(f)
        if not index_data:
            return "// LONG-TERM MEMORY STATE //\n\nMemory Index is empty."
        return f"// LONG-TERM MEMORY STATE //\n\n{json.dumps(index_data, indent=4)}"
    except (IOError, json.JSONDecodeError) as e:
        logger.error(f"Error loading memory index: {e}")
        return f"// LONG-TERM MEMORY STATE //\n\nError loading Memory Index."

def construct_system_prompt(personality_name: str, logger: Logger) -> str:
    """Constructs the full system prompt for the AI."""
    try:
        with open(OS_INSTRUCTIONS_FILE, 'r', encoding='utf-8') as f:
            os_instructions = f.read()
    except FileNotFoundError:
        logger.critical(f"'{OS_INSTRUCTIONS_FILE}' not found. Cannot construct prompt.")
        raise

    try:
        with open(AI_USER_GUIDE_FILE, 'r', encoding='utf-8') as f:
            ai_user_guide = f.read()
    except FileNotFoundError:
        logger.critical(f"'{AI_USER_GUIDE_FILE}' not found. Cannot construct prompt.")
        raise
    
    try:
        personality_path = os.path.join(PERSONALITY_DIR, f"{personality_name}.txt")
        with open(personality_path, 'r', encoding='utf-8') as f:
            personality_prompt = f.read()
    except FileNotFoundError:
        logger.error(f"Personality file for '{personality_name}' not found.")
        raise

    memory_index = _get_memory_index(logger)
    active_jobs = _get_active_jobs(logger)

    return (
        f"// HOS API REFERENCE //\n{os_instructions}\n"
        f"----------------------------------\n// HOS STRATEGIC GUIDE //\n{ai_user_guide}\n"
        f"----------------------------------\n{memory_index}\n"
        f"----------------------------------\n{active_jobs}\n"
        f"----------------------------------\n// CURRENT PERSONALITY PROFILE //\n\n{personality_prompt}"
    )