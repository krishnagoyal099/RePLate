"""
RePLate AI Integration
==============================
Handles communication with Groq API
for image and text-based food analysis.
"""

import base64
import io
from typing import Optional

from groq import Groq
from PIL import Image

from utils.prompts import (
    SYSTEM_PROMPT,
    build_image_analysis_prompt,
    build_pantry_analysis_prompt,
)


# ──────────────────────────────────────────────
# Image Preprocessing
# ──────────────────────────────────────────────

def preprocess_image(image_bytes: bytes, max_dimension: int = 1024) -> bytes:
    """
    Preprocess uploaded image for optimal API performance.

    - Converts to RGB mode
    - Resizes to max_dimension on longest side
    - Compresses to JPEG quality 85

    Args:
        image_bytes: Raw uploaded image bytes.
        max_dimension: Maximum pixel dimension for the longest side.

    Returns:
        Processed image bytes in JPEG format.
    """
    img = Image.open(io.BytesIO(image_bytes))

    # Convert to RGB (handles RGBA, palette, etc.)
    if img.mode != "RGB":
        img = img.convert("RGB")

    # Resize if needed
    if max(img.size) > max_dimension:
        img.thumbnail((max_dimension, max_dimension), Image.Resampling.LANCZOS)

    # Compress to JPEG
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=85)
    return buffer.getvalue()


# ──────────────────────────────────────────────
# Groq API Integration
# ──────────────────────────────────────────────

def _call_groq(
    prompt_text: str,
    api_key: str,
    model_name: str,
    image_bytes: Optional[bytes] = None,
) -> str:
    """
    Call Groq API with text and optional image.

    Args:
        prompt_text: The user prompt to send.
        api_key: Groq API key.
        model_name: Groq model to use.
        image_bytes: Optional preprocessed image bytes.

    Returns:
        Raw text response from the model.

    Raises:
        Exception: If the API call fails.
    """
    client = Groq(api_key=api_key)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Build user message content
    user_content = []

    if image_bytes:
        b64_image = base64.b64encode(image_bytes).decode("utf-8")
        user_content.append(
            {
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,{b64_image}",
                },
            }
        )

    user_content.append({"type": "text", "text": prompt_text})

    messages.append({"role": "user", "content": user_content})

    response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        temperature=0.4,
        max_tokens=4096,
        response_format={"type": "json_object"},
    )

    content = response.choices[0].message.content
    if not content:
        raise ValueError("Groq returned an empty response. Please try again.")

    return content


# ──────────────────────────────────────────────
# Public API Functions
# ──────────────────────────────────────────────

def analyze_image(
    image_bytes: bytes,
    dietary_restrictions: str = "None",
    model: str = "groq_vision",
    api_key: Optional[str] = None,
) -> str:
    """
    Analyze a fridge/pantry image using AI vision.

    Args:
        image_bytes: Raw uploaded image bytes.
        dietary_restrictions: Dietary restriction string (e.g., "Vegan").
        model: Model identifier.
        api_key: API key for Groq.

    Returns:
        Raw text response from the AI model.

    Raises:
        ValueError: If no API key is provided.
        Exception: If the API call fails.
    """
    if not api_key:
        raise ValueError(
            "No API key provided. Please set the GROQ_API_KEY environment variable."
        )

    # Preprocess image
    processed_bytes = preprocess_image(image_bytes)

    # Build prompt
    prompt = build_image_analysis_prompt(dietary_restrictions)

    # Map model name to actual Groq model string
    # Llama 3.2 90B Vision Preview is great for complex tasks
    actual_model = "llama-3.2-90b-vision-preview" if "90b" in model.lower() else "llama-3.2-11b-vision-preview"

    return _call_groq(prompt, api_key, model_name=actual_model, image_bytes=processed_bytes)


def analyze_pantry(
    ingredients: str,
    dietary_restrictions: str = "None",
    model: str = "groq_text",
    api_key: Optional[str] = None,
) -> str:
    """
    Analyze a text list of pantry ingredients using AI.

    Args:
        ingredients: Comma or newline separated ingredient list.
        dietary_restrictions: Dietary restriction string (e.g., "Vegan").
        model: Model identifier.
        api_key: API key for Groq.

    Returns:
        Raw text response from the AI model.

    Raises:
        ValueError: If no API key is provided.
        Exception: If the API call fails.
    """
    if not api_key:
        raise ValueError(
            "No API key provided. Please set the GROQ_API_KEY environment variable."
        )

    # Build prompt
    prompt = build_pantry_analysis_prompt(ingredients, dietary_restrictions)

    # Map model name to actual Groq model string
    actual_model = "llama-3.3-70b-versatile"

    return _call_groq(prompt, api_key, model_name=actual_model, image_bytes=None)