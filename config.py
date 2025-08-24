# config.py
# Central configuration file for the Heuristic Operating System.

# -- DIRECTORY SETTINGS --
MEMORY_DIR = "memory"
PERSONALITY_DIR = "personalities"
OS_INSTRUCTIONS_FILE = "os_instructions.txt"
AI_USER_GUIDE_FILE = "ai_user_guide.txt"
MEMORY_INDEX_FILE = "memory_index.json"
SCHEDULER_JOBS_FILE = "scheduled_jobs.json"

# -- OLLAMA SETTINGS --
OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_KEEP_ALIVE = "5m"
MODEL_NAME = "llama3-hos" # We'll still use our custom model name

# -- HARDWARE SETTINGS (New) --
# Number of layers to offload to the GPU.
# Set to a high number for maximum GPU usage, or lower to reserve VRAM.
# For a 4070 Ti Super (16GB), a value of 32 (all layers) for an 8B model is often fine.
# We'll start with 28 to leave a buffer for your game and OBS.
NUM_GPU_LAYERS = 28 

# -- SCHEDULER SETTINGS --
SCHEDULER_INTERVAL_SECONDS = 180