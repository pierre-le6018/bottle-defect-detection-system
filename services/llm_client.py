"""
Lightweight wrapper around the OpenAI Chat Completions API.
Keeps all LLM interaction logic in one place so agents stay focused on their domain.
"""

import os
from typing import Optional

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

load_dotenv()

_client: Optional[OpenAI] = None


def _get_client() -> OpenAI:
    """Lazily initialise and return the OpenAI client."""
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "OPENAI_API_KEY is not set. "
                "Copy .env.example to .env and add your key."
            )
        _client = OpenAI(api_key=api_key)
    return _client


def get_model() -> str:
    """Return the configured model name, defaulting to gpt-4o."""
    return os.getenv("OPENAI_MODEL", "gpt-4o")


def chat(system_prompt: str, user_message: str, temperature: float = 0.2) -> str:
    """Send a system + user message pair and return the assistant's reply.

    Uses a low temperature by default to favour deterministic, grounded output.
    Raises RuntimeError if the API call fails or returns an empty response.
    """
    client = _get_client()
    try:
        response = client.chat.completions.create(
            model=get_model(),
            temperature=temperature,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
        )
    except OpenAIError as exc:
        raise RuntimeError(f"OpenAI API call failed: {exc}") from exc

    content = response.choices[0].message.content
    if not content or not content.strip():
        raise RuntimeError("LLM returned an empty response.")
    return content
