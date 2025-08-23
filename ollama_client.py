# ollama_client.py
# Manages communication with the local Ollama API.

import requests
import json

# The URL of the local Ollama API.
OLLAMA_URL = "http://localhost:11434/api/chat"

# The name of the model you want to use (e.g., "llama3", "mistral", etc.)
# Make sure this model is pulled in Ollama!
MODEL_NAME = "llama3:8b-instruct-q4_K_M"

def get_completion(system_prompt: str, history: list, user_input: str) -> str:
    """
    Sends a request to the Ollama API and gets a completion.

    Args:
        system_prompt (str): The initial system prompt defining the AI's personality.
        history (list): A list of previous user/assistant messages.
        user_input (str): The user's latest message.

    Returns:
        str: The AI assistant's response text.
    """
    headers = {'Content-Type': 'application/json'}

    # Construct the message history for the API call
    messages = [
        {"role": "system", "content": system_prompt}
    ]
    messages.extend(history)
    messages.append({"role": "user", "content": user_input})

    # Create the payload for the Ollama API
    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "stream": False  # We want the full response at once
    }

    try:
        # Send the POST request to the Ollama API
        response = requests.post(OLLAMA_URL, headers=headers, data=json.dumps(payload))
        response.raise_for_status()  # Raise an exception for bad status codes (4xx or 5xx)

        # Parse the JSON response and extract the message content
        response_data = response.json()
        return response_data['message']['content']

    except requests.exceptions.ConnectionError:
        return "HOS Connection Error: Could not connect to the Ollama server. Is it running?"
    except requests.exceptions.RequestException as e:
        return f"HOS API Error: An error occurred with the API request: {e}"