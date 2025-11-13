"""
Few-Shot Training Examples for Phi3 Intent Classification
This module provides training examples for the intent classification system
to improve accuracy through few-shot learning.
"""

# Few-shot training examples organized by intent
# Each example includes queries in English, Portuguese, and Spanish
FEW_SHOT_EXAMPLES = {
    "get_location": {
        "description": "User wants to get location information (status and text) from the lastposition API. DEFAULT when user just types a boat name.",
        "examples": [
            {
                "query": "CBO Supporter",
                "expected_output": {
                    "intent": "get_location",
                    "boat_id": "CBO Supporter"
                }
            },
            {
                "query": "amberjack",
                "expected_output": {
                    "intent": "get_location",
                    "boat_id": "amberjack"
                }
            },
            {
                "query": "Norsul 9",
                "expected_output": {
                    "intent": "get_location",
                    "boat_id": "Norsul 9"
                }
            },
            {
                "query": "What's the status of CBO Supporter?",
                "expected_output": {
                    "intent": "get_location",
                    "boat_id": "CBO Supporter"
                }
            },
            {
                "query": "Qual o status do CBO Anita?",
                "expected_output": {
                    "intent": "get_location",
                    "boat_id": "CBO Anita"
                }
            },
            {
                "query": "Where is Norsul 10?",
                "expected_output": {
                    "intent": "get_location",
                    "boat_id": "Norsul 10"
                }
            },
            {
                "query": "Cuál es el estado de CBO Pacifico?",
                "expected_output": {
                    "intent": "get_location",
                    "boat_id": "CBO Pacifico"
                }
            },
            {
                "query": "Me mostra a situação do CBO Copacabana",
                "expected_output": {
                    "intent": "get_location",
                    "boat_id": "CBO Copacabana"
                }
            },
            {
                "query": "Qual o texto do Norsul 12?",
                "expected_output": {
                    "intent": "get_location",
                    "boat_id": "Norsul 12"
                }
            },
            {
                "query": "Me dá a mensagem do CBO Isabella",
                "expected_output": {
                    "intent": "get_location",
                    "boat_id": "CBO Isabella"
                }
            },
            {
                "query": "position of marlin",
                "expected_output": {
                    "intent": "get_location",
                    "boat_id": "marlin"
                }
            }
        ]
    },

    "get_operation": {
        "description": "User wants operational information (status and operation description) from the operation API",
        "examples": [
            {
                "query": "What's the operational status of CBO Supporter?",
                "expected_output": {
                    "intent": "get_operation",
                    "boat_id": "CBO Supporter"
                }
            },
            {
                "query": "Status operacional do Norsul 7",
                "expected_output": {
                    "intent": "get_operation",
                    "boat_id": "Norsul 7"
                }
            },
            {
                "query": "Qual o status da operação do CBO Vitória?",
                "expected_output": {
                    "intent": "get_operation",
                    "boat_id": "CBO Vitória"
                }
            },
            {
                "query": "Estado operacional de CBO Endeavour",
                "expected_output": {
                    "intent": "get_operation",
                    "boat_id": "CBO Endeavour"
                }
            },
            {
                "query": "Tell me about CBO Supporter",
                "expected_output": {
                    "intent": "get_operation",
                    "boat_id": "CBO Supporter"
                }
            },
            {
                "query": "O que é o CBO Anita?",
                "expected_output": {
                    "intent": "get_operation",
                    "boat_id": "CBO Anita"
                }
            },
            {
                "query": "What is CBO Arpoador?",
                "expected_output": {
                    "intent": "get_operation",
                    "boat_id": "CBO Arpoador"
                }
            },
            {
                "query": "Me fala sobre Norsul 9",
                "expected_output": {
                    "intent": "get_operation",
                    "boat_id": "Norsul 9"
                }
            },
            {
                "query": "Descrição do CBO Copacabana",
                "expected_output": {
                    "intent": "get_operation",
                    "boat_id": "CBO Copacabana"
                }
            },
            {
                "query": "Qué es CBO Pacifico?",
                "expected_output": {
                    "intent": "get_operation",
                    "boat_id": "CBO Pacifico"
                }
            },
            {
                "query": "operation details for amberjack",
                "expected_output": {
                    "intent": "get_operation",
                    "boat_id": "amberjack"
                }
            }
        ]
    },

    "list_fleet": {
        "description": "User wants to see ALL boats in the fleet (no specific boat mentioned)",
        "examples": [
            {
                "query": "list all boats",
                "expected_output": {
                    "intent": "list_fleet",
                    "boat_id": "all"
                }
            },
            {
                "query": "show my fleet",
                "expected_output": {
                    "intent": "list_fleet",
                    "boat_id": "all"
                }
            },
            {
                "query": "listar todos os barcos",
                "expected_output": {
                    "intent": "list_fleet",
                    "boat_id": "all"
                }
            },
            {
                "query": "mostrar frota",
                "expected_output": {
                    "intent": "list_fleet",
                    "boat_id": "all"
                }
            },
            {
                "query": "ver todos los barcos",
                "expected_output": {
                    "intent": "list_fleet",
                    "boat_id": "all"
                }
            }
        ]
    }
}


def get_few_shot_examples_for_prompt(max_examples_per_intent: int = 2) -> str:
    """
    Generate a formatted string of few-shot examples to include in the prompt.

    Args:
        max_examples_per_intent: Maximum number of examples to include per intent

    Returns:
        Formatted string with few-shot examples
    """
    import json

    examples_text = "\n\nHere are some examples to guide you:\n"

    for intent, data in FEW_SHOT_EXAMPLES.items():
        examples_text += f"\n### {intent.upper()} ###\n"

        # Take only the first N examples per intent
        for i, example in enumerate(data["examples"][:max_examples_per_intent]):
            query = example["query"]
            output = example["expected_output"]
            examples_text += f'User: "{query}"\n'
            examples_text += f'Response: {json.dumps(output)}\n\n'

    return examples_text


def get_all_examples() -> dict:
    """
    Get all few-shot examples.

    Returns:
        Dictionary of all examples organized by intent
    """
    return FEW_SHOT_EXAMPLES


def get_examples_by_intent(intent: str) -> list:
    """
    Get examples for a specific intent.

    Args:
        intent: The intent name (e.g., "get_code", "get_status")

    Returns:
        List of examples for that intent, or empty list if intent not found
    """
    return FEW_SHOT_EXAMPLES.get(intent, {}).get("examples", [])


def validate_model_output(intent: str, boat_id: str, test_query: str) -> dict:
    """
    Validate if the model output matches any of the few-shot examples.
    This can be used for testing and quality assurance.

    Args:
        intent: Predicted intent
        boat_id: Predicted boat_id
        test_query: The original query

    Returns:
        Dictionary with validation results
    """
    for intent_name, data in FEW_SHOT_EXAMPLES.items():
        for example in data["examples"]:
            if example["query"].lower() == test_query.lower():
                expected_intent = example["expected_output"]["intent"]
                expected_boat_id = example["expected_output"]["boat_id"]

                return {
                    "found_match": True,
                    "expected_intent": expected_intent,
                    "expected_boat_id": expected_boat_id,
                    "intent_correct": intent == expected_intent,
                    "boat_id_correct": boat_id.lower() == expected_boat_id.lower(),
                    "fully_correct": (intent == expected_intent and
                                    boat_id.lower() == expected_boat_id.lower())
                }

    return {
        "found_match": False,
        "message": "Query not found in few-shot examples"
    }


def get_training_statistics() -> dict:
    """
    Get statistics about the training examples.

    Returns:
        Dictionary with statistics
    """
    stats = {
        "total_intents": len(FEW_SHOT_EXAMPLES),
        "intents": {}
    }

    total_examples = 0
    languages = {"english": 0, "portuguese": 0, "spanish": 0}

    for intent, data in FEW_SHOT_EXAMPLES.items():
        example_count = len(data["examples"])
        stats["intents"][intent] = {
            "count": example_count,
            "description": data["description"]
        }
        total_examples += example_count

        # Simple language detection based on common patterns
        for example in data["examples"]:
            query = example["query"].lower()
            if any(word in query for word in ["qual", "o que", "me dá", "me mostra"]):
                languages["portuguese"] += 1
            elif any(word in query for word in ["cuál", "qué es", "dame"]):
                languages["spanish"] += 1
            else:
                languages["english"] += 1

    stats["total_examples"] = total_examples
    stats["language_distribution"] = languages

    return stats


if __name__ == "__main__":
    """
    Display training statistics and examples when run directly
    """
    import json

    print("=" * 60)
    print("FEW-SHOT TRAINING EXAMPLES")
    print("=" * 60)

    # Show statistics
    stats = get_training_statistics()
    print("\nTraining Statistics:")
    print(f"  Total Intents: {stats['total_intents']}")
    print(f"  Total Examples: {stats['total_examples']}")
    print(f"\nLanguage Distribution:")
    print(f"  English: {stats['language_distribution']['english']}")
    print(f"  Portuguese: {stats['language_distribution']['portuguese']}")
    print(f"  Spanish: {stats['language_distribution']['spanish']}")

    print("\nExamples per Intent:")
    for intent, data in stats["intents"].items():
        print(f"  {intent}: {data['count']} examples")

    # Show sample examples
    print("\n" + "=" * 60)
    print("SAMPLE EXAMPLES")
    print("=" * 60)

    for intent in ["get_location", "get_operation", "list_fleet"]:
        examples = get_examples_by_intent(intent)
        if examples:
            print(f"\n### {intent.upper()} ###")
            for i, example in enumerate(examples[:2], 1):
                print(f"\nExample {i}:")
                print(f"  Query: {example['query']}")
                print(f"  Expected: {json.dumps(example['expected_output'], ensure_ascii=False)}")

    # Show formatted prompt examples
    print("\n" + "=" * 60)
    print("FORMATTED FOR PROMPT (2 examples per intent)")
    print("=" * 60)
    print(get_few_shot_examples_for_prompt(max_examples_per_intent=2))
