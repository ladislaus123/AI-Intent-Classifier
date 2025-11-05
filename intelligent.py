import requests
import json
from typing import Dict, Optional
from few_shot_training import get_few_shot_examples_for_prompt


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
            "get_description",
            "list_fleet"
        ]

    def create_prompt(self, user_query: str) -> str:
        """
        Creates a structured prompt for Phi3 to extract intent and boat_id.

        Args:
            user_query: The user's natural language query

        Returns:
            Formatted prompt string
        """
        prompt = f"""You are an intent classification system for a boat tracking API that supports multiple languages (English, Portuguese, Spanish).
Your task is to analyze the user query and extract two pieces of information:
1. The intent (what the user wants to do)
2. The boat_id (which boat they're asking about) - EXTRACT THE FULL NAME including prefixes like "CBO"

Valid intents are:
- get_code: When user wants to get the code/identifier from the Assets API
  * English: "code", "identifier", "what's the code"
  * Portuguese: "código", "qual é o código", "me dá o código"
  * Spanish: "código", "cuál es el código"

- get_status: When user wants to know the current status from the lastposition API
  * English: "status", "what's the status", "current status"
  * Portuguese: "status", "qual o status", "estado", "situação"
  * Spanish: "estado", "cuál es el estado"

- get_text: When user wants to get text information from the lastposition API. ALSO use this as DEFAULT when the user just types a boat name with no other keywords.
  * English: "text", "message", "what's the text"
  * Portuguese: "texto", "mensagem", "qual o texto"
  * Spanish: "texto", "mensaje"
  * IMPORTANT: If the query is ONLY a boat name (e.g., "CBO Supporter", "Norsul 9"), use get_text

- get_status_operation: When user wants operational status from the operation API
  * English: "operational status", "operation status"
  * Portuguese: "status operacional", "status da operação"
  * Spanish: "estado operacional"

- get_description: When user EXPLICITLY asks for description or information ABOUT the boat from the operation API (requires keywords like "tell me about", "what is", "o que é")
  * English: "description", "what is", "tell me about", "describe"
  * Portuguese: "descrição", "o que é", "me fala sobre", "descreve"
  * Spanish: "descripción", "qué es", "dime sobre"

- list_fleet: When user wants to see ALL boats in their fleet (NO specific boat name mentioned)
  * English: "list all boats", "show my fleet", "all boats", "view fleet", "list boats"
  * Portuguese: "listar barcos", "mostrar frota", "todos os barcos", "ver frota"
  * Spanish: "listar barcos", "mostrar flota", "todos los barcos", "ver flota"
  * IMPORTANT: Use this ONLY when NO specific boat name is mentioned - user wants to see the entire fleet

IMPORTANT: Extract the COMPLETE boat name including any prefixes (like "CBO", "Norsul", etc.).
IMPORTANT: For list_fleet intent, set boat_id to "all" since no specific boat is being queried.

Examples:
- "CBO Supporter" -> intent: "get_text", boat_id: "CBO Supporter" (bare name = get_text)
- "Norsul 9" -> intent: "get_text", boat_id: "Norsul 9" (bare name = get_text)
- "status do CBO supporter" -> intent: "get_status", boat_id: "CBO Supporter"
- "o que é o CBO Anita" -> intent: "get_description", boat_id: "CBO Anita" (explicit "o que é")
- "list all boats" -> intent: "list_fleet", boat_id: "all" (no specific boat mentioned)
- "show my fleet" -> intent: "list_fleet", boat_id: "all" (wants to see all boats)
{get_few_shot_examples_for_prompt(max_examples_per_intent=2)}
Now analyze this user query:

User query: "{user_query}"

Respond ONLY with a JSON object in this exact format:
{{"intent": "intent_name", "boat_id": "extracted_full_boat_name"}}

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
