# os_interface.py
# Parses and executes all OS commands, including job management.

import re
import os
import json
import time
from logging import Logger
from config import MEMORY_DIR, MEMORY_INDEX_FILE, SCHEDULER_JOBS_FILE

class CommandResult:
    def __init__(self, clean_text):
        self.clean_text = clean_text
        self.new_personality = None
        self.files_to_load = []

def _read_json_file(filepath, default_value, logger: Logger):
    if not os.path.exists(filepath):
        return default_value
    with open(filepath, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            logger.warning(f"Could not decode JSON from '{filepath}'. Returning default.")
            return default_value

def _write_json_file(filepath, data, logger: Logger):
    os.makedirs(os.path.dirname(filepath) or '.', exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4)

def parse_and_execute(response_text: str, logger: Logger) -> CommandResult:
    command_pattern = r'\[OS_COMMAND:([A-Z_]+),\s*payload:({.*})\]'
    results = CommandResult(re.sub(command_pattern, '', response_text).strip())
    matches = re.finditer(command_pattern, response_text, re.DOTALL)

    for match in matches:
        command = match.group(1).strip()
        payload_str = match.group(2).strip()
        _execute_command(command, payload_str, results, logger)
    
    return results

def _execute_command(command: str, payload_str: str, results: CommandResult, logger: Logger):
    from personality_manager import construct_system_prompt
    logger.debug(f"Executing command '{command}' with payload: {payload_str}")
    try:
        payload = json.loads(payload_str)
        memory_name = payload.get("memory")

        if command == "SAVE_MEMORY":
            description = payload.get("description")
            data = payload.get("data")
            if not all([memory_name, description, data is not None]):
                logger.error("'SAVE_MEMORY' requires 'memory', 'description', and 'data'.")
                return
            index = _read_json_file(MEMORY_INDEX_FILE, {}, logger)
            index[memory_name] = description
            _write_json_file(os.path.join(MEMORY_DIR, memory_name), data, logger)
            _write_json_file(MEMORY_INDEX_FILE, index, logger)
            logger.info(f"Saved memory '{memory_name}' and updated index.")

        elif command == "DELETE_MEMORY":
            if not memory_name:
                logger.error("'DELETE_MEMORY' requires a 'memory' name.")
                return
            file_path = os.path.join(MEMORY_DIR, memory_name)
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Deleted memory file '{file_path}'.")
            else:
                logger.warning(f"Tried to delete non-existent memory file '{file_path}'.")
            index = _read_json_file(MEMORY_INDEX_FILE, {}, logger)
            if memory_name in index:
                del index[memory_name]
                _write_json_file(MEMORY_INDEX_FILE, index, logger)
                logger.info(f"Removed '{memory_name}' from memory index.")

        elif command == "LOAD_MEMORY":
            if not memory_name:
                logger.error("'LOAD_MEMORY' requires a 'memory' name.")
                return
            results.files_to_load.append(memory_name)
        
        elif command in ["SCHEDULE_TIMER", "SCHEDULE_EVENT", "COMPLETE_JOB"]:
            jobs = _read_json_file(SCHEDULER_JOBS_FILE, [], logger)
            if command == "SCHEDULE_TIMER" or command == "SCHEDULE_EVENT":
                prompt = payload.get("prompt")
                if not prompt:
                    logger.error(f"'{command}' requires a 'prompt'.")
                    return
                new_job = {"job_id": f"job_{int(time.time())}", "created_at": time.time(), "prompt": prompt}
                if command == "SCHEDULE_TIMER":
                    new_job.update({"type": "TIMER", "duration_seconds": payload.get("duration_seconds", 0)})
                else:
                    new_job.update({"type": "EVENT", "trigger": payload.get("trigger", "No trigger specified")})
                jobs.append(new_job)
                logger.info(f"Scheduled new job '{new_job['job_id']}'.")
            elif command == "COMPLETE_JOB":
                job_id = payload.get("job_id")
                if not job_id:
                    logger.error("'COMPLETE_JOB' requires a 'job_id'.")
                    return
                jobs = [j for j in jobs if j.get("job_id") != job_id]
                logger.info(f"Completed job '{job_id}'.")
            _write_json_file(SCHEDULER_JOBS_FILE, jobs, logger)

        elif command == "RELOAD_PERSONALITY":
            name = payload.get("name")
            if not name:
                logger.error("'RELOAD_PERSONALITY' requires 'name'.")
                return
            results.new_personality = name
            
    except Exception as e:
        logger.error(f"Failed to execute '{command}': {e}", exc_info=True)