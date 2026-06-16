"""
RePLate AI Response Parser
=================================
Robust JSON extraction, validation, and normalization
for AI model responses.
"""

import json
import re
from typing import Any, Dict, List, Optional


def extract_json_from_text(text: str) -> Optional[Dict[str, Any]]:
    """
    Extract JSON from AI response text using multiple strategies.

    Strategy 1: Direct JSON parse (fastest path).
    Strategy 2: Extract from markdown code blocks (```json ... ```).
    Strategy 3: Regex match for JSON-like object patterns.
    Strategy 4: Find outermost { ... } and attempt parse.

    Args:
        text: Raw AI response text.

    Returns:
        Parsed dictionary if successful, None otherwise.
    """
    if not text or not text.strip():
        return None

    # Strategy 1: Direct parse
    try:
        return json.loads(text.strip())
    except (json.JSONDecodeError, ValueError):
        pass

    # Strategy 2: Markdown code blocks
    code_block_pattern = r"```(?:json)?\s*\n?(.*?)\n?\s*```"
    matches = re.findall(code_block_pattern, text, re.DOTALL)
    for match in matches:
        try:
            return json.loads(match.strip())
        except (json.JSONDecodeError, ValueError):
            continue

    # Strategy 3: Regex for nested JSON objects
    # This pattern handles one level of nesting
    nested_pattern = r"\{[^{}]*(?:\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}[^{}]*)*\}"
    matches = re.findall(nested_pattern, text, re.DOTALL)
    # Sort by length descending — prefer larger (more complete) matches
    for match in sorted(matches, key=len, reverse=True):
        try:
            return json.loads(match)
        except (json.JSONDecodeError, ValueError):
            continue

    # Strategy 4: First { to last }
    first_brace = text.find("{")
    last_brace = text.rfind("}")
    if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
        candidate = text[first_brace : last_brace + 1]
        try:
            return json.loads(candidate)
        except (json.JSONDecodeError, ValueError):
            # Try fixing common issues
            # Remove trailing commas before } or ]
            fixed = re.sub(r",\s*([}\]])", r"\1", candidate)
            try:
                return json.loads(fixed)
            except (json.JSONDecodeError, ValueError):
                pass

    return None


def create_default_result() -> Dict[str, Any]:
    """
    Create a default/empty result structure for error fallback cases.

    Returns:
        Complete result dictionary with safe defaults.
    """
    return {
        "triage": {
            "rescue_tonight": [],
            "stable": [],
            "compost": [],
        },
        "recipe_name": "Analysis Incomplete",
        "recipe_description": (
            "We couldn't complete the analysis. Please try again with a "
            "clearer image or a more detailed ingredient list."
        ),
        "estimated_time": "N/A",
        "difficulty": "N/A",
        "recipe_steps": [],
        "ingredients_used": [],
        "food_waste_score": 0,
        "sustainability_tip": "Try uploading a clearer, well-lit photo of your fridge or pantry.",
        "carbon_footprint_savings_kg": 0.0,
        "expiry_summary": "Analysis could not be completed. Please try again.",
    }


def _normalize_triage_item(item: Any, category: str) -> Dict[str, Any]:
    """
    Normalize a single triage item to the expected structure.

    Args:
        item: Raw triage item (string, dict, or other).
        category: One of 'rescue_tonight', 'stable', 'compost'.

    Returns:
        Normalized triage item dictionary.
    """
    if isinstance(item, str):
        base = {"item": item, "freshness": "Not specified"}
        if category == "rescue_tonight":
            base.update(
                {
                    "estimated_days_left": 1,
                    "rescue_tip": "Use as soon as possible",
                }
            )
        elif category == "stable":
            base.update(
                {
                    "estimated_days_left": 5,
                    "storage_tip": "Store properly to maximize freshness",
                }
            )
        elif category == "compost":
            base.update({"reason": "Appears to be past safe consumption"})
        return base

    if isinstance(item, dict):
        result = {
            "item": str(item.get("item", "Unknown Item")),
            "freshness": str(item.get("freshness", "Not specified")),
        }
        if category == "rescue_tonight":
            result.update(
                {
                    "estimated_days_left": int(item.get("estimated_days_left", 1)),
                    "rescue_tip": str(
                        item.get("rescue_tip", "Use as soon as possible")
                    ),
                }
            )
        elif category == "stable":
            result.update(
                {
                    "estimated_days_left": int(item.get("estimated_days_left", 5)),
                    "storage_tip": str(
                        item.get("storage_tip", "Store properly for freshness")
                    ),
                }
            )
        elif category == "compost":
            result.update(
                {
                    "reason": str(
                        item.get("reason", "Appears unsafe for consumption")
                    )
                }
            )
        return result

    # Fallback for unexpected types
    return {"item": "Unknown Item", "freshness": "Not specified"}


def validate_and_normalize(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate and normalize the parsed AI response into a consistent structure.

    Ensures all required fields exist with proper types and formats.
    Fills missing fields with safe defaults.

    Args:
        data: Raw parsed dictionary from AI response.

    Returns:
        Validated and normalized result dictionary.
    """
    default = create_default_result()

    # ── Validate triage ──
    if "triage" not in data or not isinstance(data["triage"], dict):
        data["triage"] = default["triage"]
    else:
        for cat in ("rescue_tonight", "stable", "compost"):
            if cat not in data["triage"] or not isinstance(data["triage"][cat], list):
                data["triage"][cat] = []
            else:
                data["triage"][cat] = [
                    _normalize_triage_item(item, cat)
                    for item in data["triage"][cat]
                ]

    # ── Validate string fields ──
    string_fields = {
        "recipe_name": default["recipe_name"],
        "recipe_description": default["recipe_description"],
        "estimated_time": default["estimated_time"],
        "difficulty": default["difficulty"],
        "sustainability_tip": default["sustainability_tip"],
        "expiry_summary": default["expiry_summary"],
    }
    for field, fallback in string_fields.items():
        if field not in data or not isinstance(data[field], str):
            data[field] = fallback

    # ── Validate list fields ──
    if "recipe_steps" not in data or not isinstance(data["recipe_steps"], list):
        data["recipe_steps"] = default["recipe_steps"]
    else:
        data["recipe_steps"] = [str(step) for step in data["recipe_steps"]]

    if "ingredients_used" not in data or not isinstance(
        data["ingredients_used"], list
    ):
        data["ingredients_used"] = default["ingredients_used"]
    else:
        data["ingredients_used"] = [str(ing) for ing in data["ingredients_used"]]

    # ── Validate numeric fields ──
    if "food_waste_score" not in data or not isinstance(
        data["food_waste_score"], (int, float)
    ):
        # Try to extract number from string
        if isinstance(data.get("food_waste_score"), str):
            try:
                data["food_waste_score"] = int(
                    re.search(r"\d+", data["food_waste_score"]).group()
                )
            except (AttributeError, ValueError):
                data["food_waste_score"] = default["food_waste_score"]
        else:
            data["food_waste_score"] = default["food_waste_score"]
    data["food_waste_score"] = max(0, min(100, int(data["food_waste_score"])))

    if "carbon_footprint_savings_kg" not in data or not isinstance(
        data["carbon_footprint_savings_kg"], (int, float)
    ):
        data["carbon_footprint_savings_kg"] = default["carbon_footprint_savings_kg"]
    else:
        data["carbon_footprint_savings_kg"] = round(
            float(data["carbon_footprint_savings_kg"]), 1
        )

    return data


def parse_ai_response(response_text: str) -> Dict[str, Any]:
    """
    Parse the AI response text into a validated result dictionary.

    This is the main entry point for response parsing. It attempts
    multiple extraction strategies and always returns a valid result,
    falling back to defaults if parsing fails entirely.

    Args:
        response_text: Raw text response from the AI model.

    Returns:
        Validated and normalized result dictionary.
    """
    if not response_text or not response_text.strip():
        return create_default_result()

    extracted = extract_json_from_text(response_text)

    if extracted is None:
        return create_default_result()

    return validate_and_normalize(extracted)


def calculate_food_waste_score(result: Dict[str, Any]) -> int:
    """
    Calculate a food waste score from the triage results.

    Score formula:
    - Stable items contribute +100 each (fully saved)
    - Rescue items contribute +60 each (still salvageable)
    - Compost items contribute +0 each (lost)

    The raw score is the weighted average, clamped to 0-100.

    Args:
        result: Validated result dictionary.

    Returns:
        Integer score from 0 to 100.
    """
    rescue_count = len(result.get("triage", {}).get("rescue_tonight", []))
    stable_count = len(result.get("triage", {}).get("stable", []))
    compost_count = len(result.get("triage", {}).get("compost", []))

    total = rescue_count + stable_count + compost_count
    if total == 0:
        return 50  # Neutral score if no items detected

    score = int(
        (stable_count * 100 + rescue_count * 60 + compost_count * 0) / total
    )

    return max(0, min(100, score))


def get_score_message(score: int) -> str:
    """Return a contextual message based on the food waste score."""
    if score >= 90:
        return "Excellent! Your fridge is in great shape!"
    elif score >= 70:
        return "Good shape — a few items need attention soon."
    elif score >= 50:
        return "Fair — time to cook before it's too late!"
    elif score >= 30:
        return "Poor — significant waste risk. Act now!"
    else:
        return "Critical — major waste likely. Rescue mission needed!"


def create_recipe_markdown(result: Dict[str, Any]) -> str:
    """
    Create a formatted markdown string from the result for download.

    Args:
        result: Validated result dictionary.

    Returns:
        Formatted markdown string.
    """
    md = f"# RePLate Rescue Recipe\n\n"
    md += f"## {result['recipe_name']}\n\n"
    md += f"{result['recipe_description']}\n\n"
    md += f"**Time:** {result['estimated_time']}  \n"
    md += f"**Difficulty:** {result['difficulty']}\n\n"

    # Triage summary
    rescue = result["triage"]["rescue_tonight"]
    stable = result["triage"]["stable"]
    compost = result["triage"]["compost"]

    md += "---\n\n## Triage Summary\n\n"
    md += f"| Category | Items |\n|----------|-------|\n"
    md += f"| Rescue Tonight | {len(rescue)} |\n"
    md += f"| Stable | {len(stable)} |\n"
    md += f"| Compost | {len(compost)} |\n\n"

    if rescue:
        md += "**Items to use tonight:**\n"
        for item in rescue:
            md += f"- **{item['item']}** — {item.get('rescue_tip', 'Use ASAP')}\n"
        md += "\n"

    # Ingredients
    md += "---\n\n## Ingredients\n\n"
    for ing in result["ingredients_used"]:
        md += f"- {ing}\n"
    md += "\n"

    # Steps
    md += "---\n\n## Instructions\n\n"
    for i, step in enumerate(result["recipe_steps"], 1):
        md += f"{i}. {step}\n"
    md += "\n"

    # Sustainability
    md += "---\n\n## Sustainability\n\n"
    md += f"{result['sustainability_tip']}\n\n"
    md += f"**Food Waste Score:** {result['food_waste_score']}/100\n\n"
    md += f"**Carbon Footprint Savings:** ~{result['carbon_footprint_savings_kg']} kg CO₂\n\n"

    # Disclaimer
    md += "---\n\n**Disclaimer:** AI cannot reliably determine food safety. "
    md += "When in doubt, throw it out.\n"

    return md