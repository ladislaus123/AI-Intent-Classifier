import requests
import json
from typing import List, Dict, Optional


def fetch_operation(
    api_url: str,
    header1_key: str = "x-integration-system-key",
    header1_value: str = "E4pa0IPAo8IZWXJ45JWEuTrsvYY4",
    header2_key: str = "x-phone-number",
    header2_value: str = "256740932270"
) -> List[Dict]:
    """
    Fetches JSON data from an API and returns it as a list of dictionaries.

    Args:
        api_url: The API endpoint URL
        header1_key: First header key (optional)
        header1_value: First header value (optional)
        header2_key: Second header key (optional)
        header2_value: Second header value (optional)

    Returns:
        List of dictionaries containing the API response data

    Raises:
        requests.exceptions.RequestException: If the API request fails
        ValueError: If the response is not valid JSON or not a list
    """
    # Build headers dictionary
    headers = {}
    if header1_key and header1_value:
        headers[header1_key] = header1_value
    if header2_key and header2_value:
        headers[header2_key] = header2_value

    try:
        # Make the API request
        response = requests.get(api_url, headers=headers)
        response.raise_for_status()  # Raise exception for bad status codes

        # Parse JSON response
        data = response.json()

        # Handle null response (no data available)
        if data is None:
            return []

        # Ensure the response is a list
        if isinstance(data, list):
            return data
        elif isinstance(data, dict):
            # If response is a dict, wrap it in a list
            return [data]
        else:
            raise ValueError(f"Unexpected response type: {type(data)}")

    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from API: {e}")
        raise
    except json.JSONDecodeError as e:
        print(f"Error decoding JSON response: {e}")
        raise


def save_to_file(data: List[Dict], filename: str = "operation.json") -> None:
    """
    Saves the list of dictionaries to a JSON file.

    Args:
        data: List of dictionaries to save
        filename: Output filename (default: operation.json)
    """
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Data successfully saved to {filename}")
    except Exception as e:
        print(f"Error saving data to file: {e}")
        raise


def main():
    """
    Example usage of the fetch_operation function.
    Modify the parameters below for your specific use case.
    """
    # API configuration
    API_URL = "https://iotlog-ws-lb.bykonz.com/api/v1/flowdata/statusoperation?idAsset="

    try:
        # Fetch data from API using default headers
        print(f"Fetching data from {API_URL}...")
        operation = fetch_operation(api_url=API_URL)

        print(f"Successfully fetched {len(operation)} items")

        # Save to file
        save_to_file(operation, "operation.json")

        # Display first item as example
        if operation:
            print("\nFirst item preview:")
            print(json.dumps(operation[0], indent=2))

    except Exception as e:
        print(f"Failed to retrieve and save operation: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
