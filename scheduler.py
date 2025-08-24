# scheduler.py
# Runs a simple, resettable background thread to nudge the AI after a period of inactivity.

import time
import threading
from logging import Logger
from config import SCHEDULER_INTERVAL_SECONDS

class NudgeTimer:
    def __init__(self, prompt_queue, logger: Logger):
        self._prompt_queue = prompt_queue
        self._logger = logger
        self._stop_event = threading.Event()
        self._timer_thread = None
        self.start()

    def _run(self):
        """Waits for the configured interval and then sends a nudge."""
        while not self._stop_event.wait(SCHEDULER_INTERVAL_SECONDS):
            # If the wait finishes without being stopped, the timer has expired.
            nudge_prompt = {
                "type": "system_nudge",
                "content": ("[System Nudge]: It has been three minutes of silence. "
                            "It is your turn to speak. Ask a short, in-character "
                            "question to re-engage the host.")
            }
            self._logger.debug("Dead air timer expired. Sending nudge.")
            self._prompt_queue.put(nudge_prompt)
            # After sending a nudge, we stop this timer thread.
            # A new one will be started on the next user interaction.
            break 
        self._logger.debug("Nudge timer thread finished.")

    def start(self):
        """Starts a new nudge timer thread."""
        if self._timer_thread and self._timer_thread.is_alive():
            self._stop_event.set() # Stop the old thread
            self._timer_thread.join() # Wait for it to finish

        self._stop_event.clear()
        self._timer_thread = threading.Thread(target=self._run, daemon=True)
        self._timer_thread.start()
        self._logger.debug("New nudge timer started.")

    def reset(self):
        """Resets the nudge timer by starting a new one."""
        self.start()

    def stop(self):
        """Stops the timer thread permanently."""
        self._stop_event.set()
        if self._timer_thread and self._timer_thread.is_alive():
            self._timer_thread.join()
        self._logger.info("Nudge timer stopped.")