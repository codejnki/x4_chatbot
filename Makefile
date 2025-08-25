# Makefile

# The name of the final, combined Modelfile
OUTPUT_MODELFILE = llama3-combined-modelfile

# The base Modelfile that includes everything but the SYSTEM prompt
BASE_MODELFILE = llama3-base-modelfile

# The file containing the SYSTEM prompt content
TEMPLATE_FILE = llama3-system-template
MODEL_NAME = llama-hos

# The default target for 'make'
all: $(OUTPUT_MODELFILE) model

model:
	@echo "--- Creating new model: $(MODEL_NAME) from $(OUTPUT_MODELFILE) ---"
	ollama create $(MODEL_NAME) -f $(OUTPUT_MODELFILE)
	@echo "--- Model build complete ---"

# Rule to create the final Modelfile
$(OUTPUT_MODELFILE): $(BASE_MODELFILE) $(TEMPLATE_FILE)
	@echo "Combining $(BASE_MODELFILE) and $(TEMPLATE_FILE) into $(OUTPUT_MODELFILE)..."
	cat $(BASE_MODELFILE) $(TEMPLATE_FILE) > $(OUTPUT_MODELFILE)
	@echo "Done! The new Modelfile is ready."

# A phony target to clean up the generated file
.PHONY: clean
clean:
	@echo "Removing generated files..."
	rm -f $(OUTPUT_MODELFILE)
	-ollama rm $(MODEL_NAME) 
	@echo "Clean complete."