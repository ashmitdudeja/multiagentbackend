"""
Utility for robust JSON extraction from LLM responses.
Handles empty responses, markdown-wrapped JSON, and other edge cases.
"""
import json
import re


def extract_json(content: str, context: str = "LLM") -> dict:
    """
    Extract JSON from an LLM response string.
    
    Handles:
    - Clean JSON strings
    - JSON wrapped in markdown code fences (```json ... ```)
    - Leading/trailing whitespace
    
    Raises ValueError if content is empty or unparseable.
    """
    if not content or not content.strip():
        raise ValueError(f"{context}: LLM returned empty response")
    
    text = content.strip()
    
    # Strip markdown code fences if present
    fence_match = re.search(r'```(?:json)?\s*\n?(.*?)\n?\s*```', text, re.DOTALL)
    if fence_match:
        text = fence_match.group(1).strip()
    
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        # Log a snippet of the content for debugging
        preview = text[:200] + "..." if len(text) > 200 else text
        raise ValueError(
            f"{context}: Failed to parse JSON. Preview: {preview!r}"
        ) from e
