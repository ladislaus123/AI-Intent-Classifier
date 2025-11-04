import requests
import json
from typing import Dict, Optional


class Phi3IntentDecoder:
    """
    Uses Phi3 mini model via Ollama API to decode user intent and extract boat_id.
    """

    def __init__(self, ollama_url: str = "http://localhost:11434"):
        """
        Initialize the Phi3 Intent Decoder.

        Args:
            ollama_url: The base URL for Ollama API (default: http://localhost:11434)
        """
        self.ollama_url = ollama_url
        self.model_name = "phi3:mini"
        self.valid_intents = [
            "get_code",
            "get_status",
            "get_text",
            "get_status_operation",
            "get_description"
        ]

    def create_prompt(self, user_query: str) -> str:
        """
        Creates a structured prompt for Phi3 to extract intent and boat_id.

        Args:
            user_query: The user's natural language query

        Returns:
            Formatted prompt string
        """
        prompt = f"""You are an intent classification system for a boat tracking API.
Your task is to analyze the user query and extract two pieces of information:
1. The intent (what the user wants to do)
2. The boat_id (which boat they're asking about)

Valid intents are:
- get_code: When user wants to get the code/identifier from the Assets API
- get_status: When user wants to know the current status from the lastposition API
- get_text: When user wants to get text information from the lastposition API
- get_status_operation: When user wants operational status from the operation API
- get_description: When user wants description from the operation API

Extract the boat_id from the query. It could be a number, name, or identifier.

User query: "{user_query}"

Respond ONLY with a JSON object in this exact format:
{{"intent": "intent_name", "boat_id": "extracted_id"}}

If the query is unclear or doesn't match any intent, respond with:
{{"error": "Your query couldnt be resolved"}}

Response:"""
        return prompt

    def call_phi3(self, prompt: str) -> str:
        """
        Calls the Ollama API with Phi3 model.

        Args:
            prompt: The prompt to send to Phi3

        Returns:
            The model's response text

        Raises:
            requests.exceptions.RequestException: If API call fails
        """
        url = f"{self.ollama_url}/api/generate"
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "temperature": 0.1,  # Low temperature for more consistent outputs
            "format": "json"
        }

        try:
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            result = response.json()
            return result.get("response", "")
        except requests.exceptions.RequestException as e:
            print(f"Error calling Ollama API: {e}")
            raise

    def parse_response(self, response: str) -> Dict[str, str]:
        """
        Parses the Phi3 response and validates the intent.

        Args:
            response: Raw response from Phi3

        Returns:
            Dictionary with intent and boat_id or error message
        """
        try:
            # Try to parse JSON response
            data = json.loads(response.strip())

            # Check if error in response
            if "error" in data:
                return data

            # Validate intent
            intent = data.get("intent", "").strip()
            boat_id = data.get("boat_id", "").strip()

            if intent not in self.valid_intents:
                return {"error": "Your query couldnt be resolved"}

            if not boat_id:
                return {"error": "Your query couldnt be resolved"}

            return {
                "intent": intent,
                "boat_id": boat_id
            }

        except json.JSONDecodeError:
            return {"error": "Your query couldnt be resolved"}

    def decode_intent(self, user_query: str) -> Dict[str, str]:
        """
        Main method to decode user intent from natural language query.

        Args:
            user_query: The user's natural language query

        Returns:
            Dictionary containing intent and boat_id or error message
        """
        if not user_query or not user_query.strip():
            return {"error": "Your query couldnt be resolved"}

        try:
            # Create prompt
            prompt = self.create_prompt(user_query)

            # Call Phi3
            response = self.call_phi3(prompt)

            # Parse and validate response
            result = self.parse_response(response)

            return result

        except Exception as e:
            print(f"Error during intent decoding: {e}")
            return {"error": "Your query couldnt be resolved"}


def main():
    """
    Main function to run the interactive intent decoder.
    """
    print("=" * 60)
    print("Phi3 Intent Decoder - Boat Tracking System")
    print("=" * 60)
    print("\nValid queries examples:")
    print("  - What's the code for boat 123?")
    print("  - Get status of boat Alpha")
    print("  - Show me text for boat 456")
    print("  - What's the operational status of boat Beta?")
    print("  - Get description for boat 789")
    print("\nType 'quit' or 'exit' to stop")
    print("=" * 60)

    # Initialize decoder
    decoder = Phi3IntentDecoder()

    # Test Ollama connection
    try:
        print("\nTesting connection to Ollama...")
        test_response = requests.get(f"{decoder.ollama_url}/api/tags", timeout=5)
        test_response.raise_for_status()
        print("✓ Successfully connected to Ollama API")
    except Exception as e:
        print(f"✗ Failed to connect to Ollama API: {e}")
        print("Make sure Ollama is running (ollama serve)")
        return 1

    # Interactive loop
    while True:
        try:
            # Get user input
            print("\n" + "-" * 60)
            user_query = input("Enter your query: ").strip()

            # Check for exit command
            if user_query.lower() in ['quit', 'exit', 'q']:
                print("\nGoodbye!")
                break

            if not user_query:
                continue

            # Decode intent
            print("\nProcessing query with Phi3...")
            result = decoder.decode_intent(user_query)

            # Display result
            print("\nResult:")
            print(json.dumps(result, indent=2))

        except KeyboardInterrupt:
            print("\n\nInterrupted by user. Goodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")

    return 0


if __name__ == "__main__":
    exit(main())
