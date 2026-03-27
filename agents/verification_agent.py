"""
Verification Agent
------------------
Compares the original requirement text with the generated specification
and produces a verification report.
"""

from prompts.verification_prompt import SYSTEM_PROMPT
from services.llm_client import chat


def verify_specification(original_text: str, specification: str) -> str:
    """Compare original text against the generated spec and return a report."""
    user_message = (
        "--- BEGIN ORIGINAL DOCUMENT ---\n\n"
        f"{original_text}\n\n"
        "--- END ORIGINAL DOCUMENT ---\n\n"
        "--- BEGIN SPECIFICATION ---\n\n"
        f"{specification}\n\n"
        "--- END SPECIFICATION ---"
    )
    return chat(SYSTEM_PROMPT, user_message)
