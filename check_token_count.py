"""
Token Counter for Phi3 Prompt
Estimates token count to ensure it fits within Phi3 Mini's context window
"""

import tiktoken
from intelligent import Phi3IntentDecoder


def count_tokens_tiktoken(text: str, encoding_name: str = "cl100k_base") -> int:
    """
    Count tokens using tiktoken (approximation for Phi3).
    Phi3 uses a similar tokenizer to GPT models.

    Args:
        text: The text to count tokens for
        encoding_name: The encoding to use (cl100k_base is close to Phi3)

    Returns:
        Approximate token count
    """
    try:
        encoding = tiktoken.get_encoding(encoding_name)
        tokens = encoding.encode(text)
        return len(tokens)
    except Exception as e:
        print(f"Tiktoken not available: {e}")
        return None


def count_tokens_simple(text: str) -> int:
    """
    Simple token estimation (roughly 4 characters per token).
    This is a rough approximation but works without dependencies.

    Args:
        text: The text to count tokens for

    Returns:
        Approximate token count
    """
    # Rough estimate: ~4 characters per token
    # This is conservative and tends to overestimate
    return len(text) // 4


def analyze_prompt_size():
    """
    Analyze the size of the prompt with few-shot examples
    """
    print("=" * 70)
    print("PHI3 MINI PROMPT TOKEN ANALYSIS")
    print("=" * 70)

    # Phi3 Mini context window sizes
    phi3_mini_context = {
        "4k": 4096,
        "128k": 131072  # Phi3 Mini 128k variant
    }

    print("\nPhi3 Mini Context Windows:")
    print(f"  - Standard (4k): {phi3_mini_context['4k']:,} tokens")
    print(f"  - Extended (128k): {phi3_mini_context['128k']:,} tokens")

    # Create a sample prompt
    decoder = Phi3IntentDecoder()
    sample_query = "What's the status of CBO Supporter?"
    full_prompt = decoder.create_prompt(sample_query)

    # Count characters
    char_count = len(full_prompt)

    # Estimate tokens using simple method
    estimated_tokens_simple = count_tokens_simple(full_prompt)

    # Try tiktoken if available
    estimated_tokens_tiktoken = count_tokens_tiktoken(full_prompt)

    print("\n" + "=" * 70)
    print("PROMPT SIZE ANALYSIS")
    print("=" * 70)
    print(f"\nCharacters: {char_count:,}")
    print(f"Estimated tokens (simple method): ~{estimated_tokens_simple:,}")

    if estimated_tokens_tiktoken:
        print(f"Estimated tokens (tiktoken): ~{estimated_tokens_tiktoken:,}")
        primary_estimate = estimated_tokens_tiktoken
    else:
        primary_estimate = estimated_tokens_simple

    # Calculate percentages for both context windows
    print("\n" + "=" * 70)
    print("CONTEXT WINDOW USAGE")
    print("=" * 70)

    for variant, max_tokens in phi3_mini_context.items():
        percentage = (primary_estimate / max_tokens) * 100
        remaining = max_tokens - primary_estimate

        print(f"\nPhi3 Mini {variant.upper()}:")
        print(f"  Prompt tokens: ~{primary_estimate:,}")
        print(f"  Max context: {max_tokens:,}")
        print(f"  Usage: {percentage:.2f}%")
        print(f"  Remaining for response: ~{remaining:,} tokens")

        if percentage < 50:
            status = "[EXCELLENT] - Plenty of room"
        elif percentage < 75:
            status = "[GOOD] - Acceptable usage"
        elif percentage < 90:
            status = "[WARNING] - High usage"
        else:
            status = "[CRITICAL] - May exceed limit"

        print(f"  Status: {status}")

    # Break down the prompt components
    print("\n" + "=" * 70)
    print("PROMPT COMPONENT BREAKDOWN")
    print("=" * 70)

    # Split prompt into sections
    lines = full_prompt.split('\n')

    # Find section markers
    sections = {
        "Instructions": 0,
        "Few-shot examples": 0,
        "User query": 0,
        "Response format": 0
    }

    current_section = "Instructions"
    for line in lines:
        line_tokens = count_tokens_simple(line)

        if "Here are some examples" in line:
            current_section = "Few-shot examples"
        elif "Now analyze this user query" in line:
            current_section = "User query"
        elif "Respond ONLY" in line:
            current_section = "Response format"

        sections[current_section] += line_tokens

    print("\nToken distribution by section:")
    total_estimated = sum(sections.values())
    for section, tokens in sections.items():
        percentage = (tokens / total_estimated) * 100 if total_estimated > 0 else 0
        print(f"  {section:25s}: ~{tokens:4d} tokens ({percentage:5.1f}%)")

    print(f"\n  {'TOTAL':25s}: ~{total_estimated:4d} tokens")

    # Recommendations
    print("\n" + "=" * 70)
    print("RECOMMENDATIONS")
    print("=" * 70)

    if primary_estimate < 1000:
        print("\n[OK] Your prompt is well-optimized!")
        print("   - Fits comfortably in Phi3 Mini's context window")
        print("   - Leaves plenty of room for model response")
        print("   - Few-shot examples are included without issues")
    elif primary_estimate < 2000:
        print("\n[OK] Your prompt is acceptable")
        print("   - Works with standard Phi3 Mini (4k context)")
        print("   - Consider reducing examples if response needs more space")
    else:
        print("\n[WARNING] Consider optimizing:")
        print("   - Reduce few-shot examples per intent")
        print("   - Shorten instruction text")
        print("   - Remove redundant examples")
        print("   - Use Phi3 Mini 128k variant for safety")

    return {
        "characters": char_count,
        "estimated_tokens": primary_estimate,
        "context_4k": phi3_mini_context["4k"],
        "context_128k": phi3_mini_context["128k"],
        "usage_4k_percent": (primary_estimate / phi3_mini_context["4k"]) * 100,
        "usage_128k_percent": (primary_estimate / phi3_mini_context["128k"]) * 100
    }


if __name__ == "__main__":
    try:
        results = analyze_prompt_size()

        print("\n" + "=" * 70)
        print("QUICK SUMMARY")
        print("=" * 70)
        print(f"\nYour prompt uses approximately {results['estimated_tokens']:,} tokens")
        print(f"This is {results['usage_4k_percent']:.1f}% of Phi3 Mini 4k context window")
        print(f"This is {results['usage_128k_percent']:.3f}% of Phi3 Mini 128k context window")

        if results['usage_4k_percent'] < 50:
            print("\n[VERDICT] Your prompt is perfectly sized!")
        else:
            print("\n[VERDICT] Consider using fewer examples or Phi3 128k variant")

    except Exception as e:
        print(f"\n[ERROR] Error during analysis: {e}")
        import traceback
        traceback.print_exc()
