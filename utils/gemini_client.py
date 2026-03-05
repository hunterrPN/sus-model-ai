"""
Gemini Client - March 2026 Compatible (google-genai SDK)
Auto-loads GEMINI_API_KEY from .env
"""

import os
import logging
from typing import Optional

from dotenv import load_dotenv
from google import genai
from google.genai import types

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()  # Loads .env automatically

DEFAULT_MODEL = "gemini-2.5-flash"
DEFAULT_TEMPERATURE = 0.4
DEFAULT_MAX_TOKENS = 1024

_client: Optional[genai.Client] = None

def get_client() -> genai.Client:
    global _client
    if _client is not None:
        return _client

    try:
        _client = genai.Client()  # ← auto uses GEMINI_API_KEY from env
        logger.info("Gemini client created successfully")
        return _client
    except Exception as e:
        logger.error(f"Client creation failed: {e}")
        raise RuntimeError(
            "Gemini client init failed. Check:\n"
            "1. GEMINI_API_KEY in .env (fresh key from https://aistudio.google.com/app/apikey)\n"
            "2. pip install -U google-genai\n"
            "3. No extra spaces/quotes in .env file"
        )

def generate_content(
    prompt: str,
    model: str = DEFAULT_MODEL,
    temperature: Optional[float] = None,
    max_output_tokens: Optional[int] = None,
) -> str:
    if not prompt.strip():
        raise ValueError("Empty prompt")

    try:
        client = get_client()

        config = types.GenerateContentConfig(
            temperature=temperature if temperature is not None else DEFAULT_TEMPERATURE,
            max_output_tokens=max_output_tokens if max_output_tokens is not None else DEFAULT_MAX_TOKENS,
            top_p=0.95,
        )

        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=config,
        )

        if not response.text:
            raise RuntimeError("Empty response from Gemini")

        logger.info(f"Content generated (model: {model})")
        return response.text.strip()

    except Exception as e:
        logger.error(f"Generation error: {str(e)}", exc_info=True)
        raise RuntimeError(f"Gemini error: {str(e)}")

if __name__ == "__main__":
    try:
        test = generate_content("Hello Gemini, say 'Connected!'")
        print("Test OK:", test)
    except Exception as e:
        print("Test FAIL:", str(e))