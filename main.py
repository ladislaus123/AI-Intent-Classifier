import json
from typing import Dict, Optional, Tuple
from retrieve_assets import fetch_assets
from retrieve_operation import fetch_operation
from retrieve_last_position import fetch_last_position
from intelligent import Phi3IntentDecoder
from rapidfuzz import fuzz, process


class BoatQuerySystem:
    """
    Main system that combines asset retrieval and intelligent query processing.
    """

    def __init__(self):
        """Initialize the boat query system."""
        self.decoder = Phi3IntentDecoder()
        self.assets = []
        self.asset_dict = {}
        self.operations = []
        self.operation_dict = {}

    def load_assets(self, force_refresh: bool = False) -> bool:
        """
        Load assets from API or cached file.

        Args:
            force_refresh: If True, always fetch from API. If False, try to load from file first.

        Returns:
            True if assets loaded successfully, False otherwise
        """
        # Try to load from file first if not forcing refresh
        if not force_refresh:
            try:
                print("Loading assets from cache (assets.json)...")
                with open("assets.json", 'r', encoding='utf-8') as f:
                    self.assets = json.load(f)
                print(f"Loaded {len(self.assets)} assets from cache")
                self._build_asset_dict()
                return True
            except FileNotFoundError:
                print("No cached assets found. Fetching from API...")
            except Exception as e:
                print(f"Error loading cached assets: {e}")
                print("Fetching from API...")

        # Fetch from API
        try:
            print("Fetching assets from API...")
            api_url = "https://iotlog-ws-lb.bykonz.com/api/v1/flowdata/assets"
            self.assets = fetch_assets(api_url=api_url)
            print(f"Fetched {len(self.assets)} assets from API")

            # Save to file for future use
            with open("assets.json", 'w', encoding='utf-8') as f:
                json.dump(self.assets, f, indent=2, ensure_ascii=False)

            # Build lookup dictionary
            self._build_asset_dict()
            return True

        except Exception as e:
            print(f"Failed to load assets: {e}")
            return False

    def _build_asset_dict(self):
        """
        Build a dictionary for quick lookup of assets by name and ID.
        Includes indexing by name without common prefixes for better fuzzy matching.
        """
        self.asset_dict = {}

        for asset in self.assets:
            # Index by ID
            asset_id = asset.get("id") or asset.get("_id") or asset.get("assetId")
            if asset_id:
                self.asset_dict[str(asset_id).lower()] = asset

            # Index by name/title
            name = asset.get("name") or asset.get("title") or asset.get("assetName")
            if name:
                name_lower = str(name).lower()
                self.asset_dict[name_lower] = asset

                # Also index by name without common prefixes (CBO, NORSUL, etc.)
                # This improves fuzzy matching for queries like "anitt" -> "Anita"
                for prefix in ['cbo ', 'norsul ', 'pio ', 'rya ']:
                    if name_lower.startswith(prefix):
                        name_without_prefix = name_lower[len(prefix):].strip()
                        if name_without_prefix:
                            self.asset_dict[name_without_prefix] = asset
                        break

            # Index by code if available
            code = asset.get("code") or asset.get("assetCode")
            if code:
                self.asset_dict[str(code).lower()] = asset

        print(f"Built asset lookup dictionary with {len(self.asset_dict)} entries")

    def load_operations(self, force_refresh: bool = False) -> bool:
        """
        Load operations from API or cached file.

        Args:
            force_refresh: If True, always fetch from API. If False, try to load from file first.

        Returns:
            True if operations loaded successfully, False otherwise
        """
        # Try to load from file first if not forcing refresh
        if not force_refresh:
            try:
                print("Loading operations from cache (operation.json)...")
                with open("operation.json", 'r', encoding='utf-8') as f:
                    self.operations = json.load(f)
                print(f"Loaded {len(self.operations)} operations from cache")
                self._build_operation_dict()
                return True
            except FileNotFoundError:
                print("No cached operations found. Fetching from API...")
            except Exception as e:
                print(f"Error loading cached operations: {e}")
                print("Fetching from API...")

        # Fetch from API
        try:
            print("Fetching operations from API...")
            api_url = "https://iotlog-ws-lb.bykonz.com/api/v1/flowdata/operation"
            self.operations = fetch_operation(api_url=api_url)
            print(f"Fetched {len(self.operations)} operations from API")

            # Save to file for future use
            with open("operation.json", 'w', encoding='utf-8') as f:
                json.dump(self.operations, f, indent=2, ensure_ascii=False)

            # Build lookup dictionary
            self._build_operation_dict()
            return True

        except Exception as e:
            print(f"Failed to load operations: {e}")
            return False

    def _build_operation_dict(self):
        """
        Build a dictionary for quick lookup of operations by asset ID.
        """
        self.operation_dict = {}

        for operation in self.operations:
            # Index by asset ID
            asset_id = operation.get("assetId") or operation.get("asset_id") or operation.get("id")
            if asset_id:
                # Store operations by asset_id (can have multiple operations per asset)
                key = str(asset_id).lower()
                if key not in self.operation_dict:
                    self.operation_dict[key] = []
                self.operation_dict[key].append(operation)

        print(f"Built operation lookup dictionary with {len(self.operation_dict)} asset entries")

    def find_boat_id(self, boat_identifier: str, fuzzy_threshold: int = 80) -> Tuple[Optional[str], Optional[str], int]:
        """
        Find the actual boat ID from the assets dictionary using the identifier.
        Uses fuzzy matching if exact match is not found.

        Args:
            boat_identifier: The boat name, code, or ID from user query
            fuzzy_threshold: Minimum similarity score (0-100) for fuzzy matching (default: 80)

        Returns:
            Tuple of (boat_id, matched_name, similarity_score)
        """
        # Try direct lookup (case-insensitive)
        key = str(boat_identifier).lower()
        asset = self.asset_dict.get(key)

        if asset:
            # Return the actual ID field with 100% match
            boat_id = (asset.get("id") or
                      asset.get("_id") or
                      asset.get("assetId") or
                      boat_identifier)
            matched_name = asset.get("name") or asset.get("title") or key
            return (boat_id, matched_name, 100)

        # If no exact match, try fuzzy matching
        if not self.asset_dict:
            return (boat_identifier, None, 0)

        # Get all possible keys for fuzzy matching
        all_keys = list(self.asset_dict.keys())

        # Use RapidFuzz to find the best match
        result = process.extractOne(
            key,
            all_keys,
            scorer=fuzz.ratio,
            score_cutoff=fuzzy_threshold
        )

        if result:
            matched_key, score, _ = result
            asset = self.asset_dict[matched_key]

            boat_id = (asset.get("id") or
                      asset.get("_id") or
                      asset.get("assetId") or
                      matched_key)
            matched_name = asset.get("name") or asset.get("title") or matched_key

            return (boat_id, matched_name, int(score))

        # If no fuzzy match found, return the original identifier
        return (boat_identifier, None, 0)

    def get_boat_info(self, boat_identifier: str) -> Optional[Dict]:
        """
        Get full boat information from assets.

        Args:
            boat_identifier: The boat name, code, or ID

        Returns:
            Asset dictionary if found, None otherwise
        """
        key = str(boat_identifier).lower()
        return self.asset_dict.get(key)

    def fetch_boat_operation(self, boat_id: str) -> Optional[Dict]:
        """
        Fetch operation data for a specific boat ID from the API.

        Args:
            boat_id: The boat/asset ID

        Returns:
            Operation data dictionary if successful, None otherwise
        """
        try:
            api_url = f"https://iotlog-ws-lb.bykonz.com/api/v1/flowdata/statusoperation?idAsset={boat_id}"
            print(f"Fetching operation data for boat ID: {boat_id}")
            operation_data = fetch_operation(api_url=api_url)

            if operation_data and len(operation_data) > 0:
                # Return the first operation or combine if multiple
                return operation_data[0] if len(operation_data) == 1 else {"operations": operation_data}
            return None

        except Exception as e:
            print(f"Error fetching operation data: {e}")
            return None

    def fetch_boat_last_position(self, boat_id: str) -> Optional[Dict]:
        """
        Fetch last position data for a specific boat ID from the API.

        Args:
            boat_id: The boat/asset ID

        Returns:
            Last position data dictionary if successful, None otherwise
        """
        try:
            api_url = f"https://iotlog-ws-lb.bykonz.com/api/v1/flowdata/lastposition?idAsset={boat_id}"
            print(f"Fetching last position data for boat ID: {boat_id}")
            position_data = fetch_last_position(api_url=api_url)

            if position_data and len(position_data) > 0:
                # Return the first position or combine if multiple
                return position_data[0] if len(position_data) == 1 else {"positions": position_data}
            return None

        except Exception as e:
            print(f"Error fetching last position data: {e}")
            return None

    def process_query(self, user_query: str) -> Dict:
        """
        Process a user query: decode intent and resolve boat ID.

        Args:
            user_query: Natural language query from user

        Returns:
            Dictionary with intent, boat_id, and boat_info
        """
        # Decode intent using Phi3
        print("\nProcessing query with Phi3...")
        result = self.decoder.decode_intent(user_query)

        # Check for errors
        if "error" in result:
            return result

        # Extract intent and boat identifier
        intent = result.get("intent")
        boat_identifier = result.get("boat_id")

        # Handle list_fleet intent - return all boat names
        if intent == "list_fleet":
            boat_names = []
            for asset in self.assets:
                name = asset.get("name") or asset.get("title") or asset.get("assetName")
                if name:
                    boat_names.append(name)

            return {
                "intent": "list_fleet",
                "boat_names": boat_names,
                "total_boats": len(boat_names),
                "boat_found": True
            }

        # Resolve boat ID from assets using fuzzy matching
        actual_boat_id, matched_name, similarity_score = self.find_boat_id(boat_identifier)

        # Build response
        response = {
            "intent": intent,
            "boat_id": actual_boat_id,
            "original_identifier": boat_identifier,
            "similarity_score": similarity_score
        }

        if similarity_score > 0:
            # Boat found (either exact or fuzzy match)
            response["boat_found"] = True
            response["matched_name"] = matched_name
            response["match_type"] = "exact" if similarity_score == 100 else "fuzzy"

            # Get full boat info for the matched boat
            matched_asset = self.asset_dict.get(matched_name.lower() if matched_name else "")
            if matched_asset:
                response["boat_info"] = {
                    "name": matched_asset.get("name") or matched_asset.get("title"),
                    "code": matched_asset.get("code") or matched_asset.get("assetCode"),
                    "id": matched_asset.get("id") or matched_asset.get("_id")
                }

            # If intent requires operation data, fetch it
            operation_intents = ["get_status_operation", "get_description"]
            if intent in operation_intents:
                operation_data = self.fetch_boat_operation(actual_boat_id)
                if operation_data:
                    response["operation_data"] = operation_data

                    # Extract specific fields based on intent
                    if intent == "get_status_operation":
                        response["result"] = operation_data.get("status") or operation_data.get("operationStatus")
                    elif intent == "get_description":
                        response["result"] = operation_data.get("description") or operation_data.get("operationDescription")
                else:
                    response["warning"] = f"No operation data found for boat ID: {actual_boat_id}"

            # If intent requires last position data, fetch it
            position_intents = ["get_status", "get_text"]
            if intent in position_intents:
                position_data = self.fetch_boat_last_position(actual_boat_id)
                if position_data:
                    response["position_data"] = position_data

                    # Extract specific fields based on intent
                    if intent == "get_status":
                        response["result"] = position_data.get("status") or position_data.get("positionStatus")
                    elif intent == "get_text":
                        response["result"] = position_data.get("text") or position_data.get("positionText") or position_data.get("message")
                else:
                    response["warning"] = f"No position data found for boat ID: {actual_boat_id}"

            # If intent is get_code, extract from assets
            if intent == "get_code":
                if matched_asset:
                    response["result"] = matched_asset.get("code") or matched_asset.get("assetCode")
                else:
                    response["warning"] = f"No code found for boat ID: {actual_boat_id}"

        else:
            # No match found
            response["boat_found"] = False
            response["warning"] = f"Boat '{boat_identifier}' not found in assets"

        return response

    def display_result(self, result: Dict):
        """
        Display the query result in a formatted way.

        Args:
            result: The result dictionary from process_query
        """
        print("\n" + "=" * 60)
        print("QUERY RESULT")
        print("=" * 60)

        if "error" in result:
            print(f"❌ Error: {result['error']}")
            return

        print(f"Intent: {result['intent']}")

        # Handle list_fleet intent specially
        if result.get('intent') == 'list_fleet':
            boat_names = result.get('boat_names', [])
            total = result.get('total_boats', 0)
            print(f"\n🚢 Fleet List ({total} boats):")
            for i, name in enumerate(boat_names, 1):
                print(f"  {i}. {name}")
            print("\n" + "=" * 60)
            return

        print(f"Boat ID: {result['boat_id']}")

        if result.get("boat_found"):
            boat_info = result.get("boat_info", {})
            match_type = result.get("match_type", "unknown")
            similarity = result.get("similarity_score", 0)

            # Show match information
            if match_type == "fuzzy":
                print(f"\nBoat Found (Fuzzy Match - {similarity}% similarity):")
                print(f"  You searched for: '{result.get('original_identifier')}'")
                print(f"  Best match: '{result.get('matched_name')}'")
            else:
                print(f"\nBoat Found (Exact Match):")

            print(f"  Name: {boat_info.get('name', 'N/A')}")
            print(f"  Code: {boat_info.get('code', 'N/A')}")
            print(f"  ID: {boat_info.get('id', 'N/A')}")

            # Display the result based on intent
            intent = result.get("intent")

            # Display operation data if available
            if "operation_data" in result:
                print(f"\nOperation Data Retrieved:")
                if "result" in result:
                    if intent == "get_status_operation":
                        print(f"  Status: {result['result']}")
                    elif intent == "get_description":
                        print(f"  Description: {result['result']}")

                # Show full operation data in compact format
                operation_data = result.get("operation_data", {})
                if operation_data and not isinstance(operation_data, list):
                    print(f"\n  Full Operation Data:")
                    for key, value in list(operation_data.items())[:5]:  # Show first 5 fields
                        print(f"    {key}: {value}")

            # Display position data if available
            elif "position_data" in result:
                print(f"\nLast Position Data Retrieved:")
                if "result" in result:
                    if intent == "get_status":
                        print(f"  Status: {result['result']}")
                    elif intent == "get_text":
                        print(f"  Text: {result['result']}")

                # Show full position data in compact format
                position_data = result.get("position_data", {})
                if position_data and not isinstance(position_data, list):
                    print(f"\n  Full Position Data:")
                    for key, value in list(position_data.items())[:5]:  # Show first 5 fields
                        print(f"    {key}: {value}")

            # Display code if that's the intent
            elif intent == "get_code" and "result" in result:
                print(f"\nCode Retrieved:")
                print(f"  Code: {result['result']}")

            # Display warnings if any
            elif "warning" in result:
                print(f"\n⚠ {result['warning']}")
        else:
            print(f"\n⚠ Warning: {result.get('warning', 'Boat not found')}")

        print("\n" + "=" * 60)


def main():
    """
    Main interactive CLI application.
    """
    print("=" * 60)
    print("BOAT QUERY SYSTEM")
    print("Powered by Phi3 Mini + Assets API")
    print("=" * 60)

    # Initialize system
    system = BoatQuerySystem()

    # Load assets
    print("\nInitializing system...")
    assets_loaded = system.load_assets()
    if not assets_loaded:
        print("\n❌ Failed to load assets. Please check your connection.")
        print("You can still continue, but boat name resolution won't work.")
        response = input("\nContinue anyway? (y/n): ")
        if response.lower() != 'y':
            return 1

    print("System initialized successfully")
    print("  Operation data will be fetched on-demand for each query")

    # Test Ollama connection
    try:
        print("\nTesting Ollama connection...")
        import requests
        test_response = requests.get(f"{system.decoder.ollama_url}/api/tags", timeout=5)
        test_response.raise_for_status()
        print("Successfully connected to Ollama API")
    except Exception as e:
        print(f"Failed to connect to Ollama API: {e}")
        print("Make sure Ollama is running with: ollama serve")
        return 1

    # Display help
    print("\n" + "=" * 60)
    print("EXAMPLE QUERIES:")
    print("  - What's the code for boat [name]?")
    print("  - Get status of boat [name]")
    print("  - Show me text for boat [name]")
    print("  - What's the operational status of [name]?")
    print("  - Get description for boat [name]")
    print("\nCOMMANDS:")
    print("  - 'refresh' - Reload assets from API")
    print("  - 'list' - Show all available boats")
    print("  - 'quit' or 'exit' - Exit the program")
    print("=" * 60)

    # Interactive loop
    while True:
        try:
            print("\n" + "-" * 60)
            user_query = input("Enter your query: ").strip()

            # Check for exit command
            if user_query.lower() in ['quit', 'exit', 'q']:
                print("\nGoodbye!")
                break

            # Check for refresh command
            if user_query.lower() == 'refresh':
                system.load_assets(force_refresh=True)
                continue

            # Check for list command
            if user_query.lower() == 'list':
                print(f"\nAvailable boats ({len(system.assets)} total):")
                for i, asset in enumerate(system.assets[:20], 1):  # Show first 20
                    name = asset.get("name") or asset.get("title") or "N/A"
                    code = asset.get("code") or asset.get("assetCode") or "N/A"
                    print(f"  {i}. {name} (Code: {code})")
                if len(system.assets) > 20:
                    print(f"  ... and {len(system.assets) - 20} more")
                continue

            if not user_query:
                continue

            # Process query
            result = system.process_query(user_query)
            system.display_result(result)

        except KeyboardInterrupt:
            print("\n\nInterrupted by user. Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()

    return 0


if __name__ == "__main__":
    exit(main())
