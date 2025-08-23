# scheduler.py
# Runs a simple background thread to periodically "nudge" the AI.

import time
import threading
from queue import Queue
from logging import Logger
from config import SCHEDULER_INTERVAL_SECONDS

class Scheduler:
    def __init__(self, prompt_queue: Queue, logger: Logger):
        self._prompt_queue = prompt_queue
        self._logger = logger # Store the logger
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self):
        """Starts the scheduler's background thread."""
        self._thread.start()
        self._logger.info("Scheduler thread started.")

    def _run(self):
        """The main loop for the scheduler thread."""
        while True:
            time.sleep(SCHEDULER_INTERVAL_SECONDS)
            nudge_prompt = {
                "type": "system_nudge",
                "content": "[System Nudge]: A quiet moment has passed. Perform a cognitive cycle."
            }
            # Replaced print with a debug-level log message
            self._logger.debug("Scheduler sending nudge to prompt queue.")
            self._prompt_queue.put(nudge_prompt)