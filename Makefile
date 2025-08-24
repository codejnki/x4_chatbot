# Makefile for building and managing the Ollama model

# --- Variables ---
# Use these variables to easily change the model name and file path.
MODEL_NAME = llama3-hos
MODEL_FILE = .\llama3-hos-modelfile

# --- Targets ---

# Phony targets are not actual files. Declaring them prevents conflicts
# if a file with the same name as the target exists.
.PHONY: model clean all

# Default target that runs when you just type 'make'
all: model

# The main target to build the model.
# It depends on the 'clean' target, so 'clean' will always run first.
model: clean
	@echo "--- Creating new model: $(MODEL_NAME) from $(MODEL_FILE) ---"
	ollama create $(MODEL_NAME) -f $(MODEL_FILE)
	@echo "--- Model build complete ---"

# The target to clean up the old model.
# The '-' prefix tells make to ignore errors.
clean:
	@echo "--- Removing old model if it exists: $(MODEL_NAME) ---"
	-ollama rm $(MODEL_NAME) 