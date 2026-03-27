"""
Requirement Agent
-----------------
Takes raw requirement text and produces a structured markdown specification.
"""

from prompts.requirement_prompt import SYSTEM_PROMPT
from services.llm_client import chat


def generate_specification(raw_text: str) -> str:
    """Send the raw document text to the LLM and return a refined markdown spec."""
    user_message = (
        "Below is the full text extracted from a requirement document. "
        "Produce a refined markdown specification following your instructions. "
        "Extract only what is present — do not add anything that is not stated below.\n\n"
        "--- BEGIN SOURCE DOCUMENT ---\n\n"
        f"{raw_text}\n\n"
        "--- END SOURCE DOCUMENT ---"
    )
    return chat(SYSTEM_PROMPT, user_message)
