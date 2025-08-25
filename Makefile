# Makefile for Project Synapse (PowerShell Compatible)

# --- Variables ---
# The base Modelfile that includes everything but the SYSTEM prompt
BASE_MODELFILE = llama3-base-modelfile
# The file containing the SYSTEM prompt content
TEMPLATE_FILE = llama3-system-template
# The name for the final ollama model
MODEL_NAME = llama-hos
# Define a name for the temporary combined file
OUTPUT_MODELFILE = llama3-combined-modelfile

# --- Targets ---

# The default target for 'make'.
.PHONY: all
all: model

# This target now uses PowerShell to reliably combine the files, create
# the model, and then remove the temporary file.
.PHONY: model
model: $(BASE_MODELFILE) $(TEMPLATE_FILE)
	@echo "--- Combining templates and creating new model: $(MODEL_NAME) ---"
	@powershell -Command "Get-Content $(BASE_MODELFILE), $(TEMPLATE_FILE) | Out-File -FilePath $(OUTPUT_MODELFILE) -Encoding utf8; ollama create $(MODEL_NAME) -f $(OUTPUT_MODELFILE); Remove-Item $(OUTPUT_MODELFILE)"
	@echo "--- Model build complete ---"

# Removes the ollama model.
.PHONY: clean
clean:
	@echo "--- Removing ollama model: $(MODEL_NAME) ---"
	@-ollama rm $(MODEL_NAME)
	@echo "--- Clean complete ---"