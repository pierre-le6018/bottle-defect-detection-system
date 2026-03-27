"""
app.py – Pipeline orchestrator
================================
Runs the two-agent workflow end-to-end:

  1. Load a requirement document (PDF or Markdown)
  2. Requirement Agent  → refined specification
  3. Verification Agent → verification report

Usage:
    python app.py <path-to-document>
    python app.py sample_docs/bottle_defect_requirement.pdf
"""

import os
import sys

from services.document_loader import load_document
from agents.requirement_agent import generate_specification
from agents.verification_agent import verify_specification

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "outputs")
SPEC_FILE = os.path.join(OUTPUT_DIR, "refined_spec.md")
REPORT_FILE = os.path.join(OUTPUT_DIR, "verification_report.md")


def save_output(content: str, path: str) -> None:
    """Write content to a markdown file, creating directories if needed."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  Saved -> {path}")


def run_pipeline(document_path: str) -> None:
    """Execute the full extraction-and-verification pipeline."""

    print(f"\n[1/3] Loading document: {document_path}")
    raw_text = load_document(document_path)
    print(f"  Extracted {len(raw_text):,} characters of text.")

    print("\n[2/3] Running Requirement Agent ...")
    specification = generate_specification(raw_text)
    save_output(specification, SPEC_FILE)

    print("\n[3/3] Running Verification Agent ...")
    report = verify_specification(raw_text, specification)
    save_output(report, REPORT_FILE)

    print("\nPipeline complete.")
    print(f"  Refined spec:         {SPEC_FILE}")
    print(f"  Verification report:  {REPORT_FILE}\n")


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python app.py <path-to-document>")
        print("Example: python app.py sample_docs/bottle_defect_requirement.pdf")
        sys.exit(1)

    document_path = sys.argv[1]

    try:
        run_pipeline(document_path)
    except FileNotFoundError as exc:
        print(f"\nFile error: {exc}", file=sys.stderr)
        sys.exit(1)
    except ValueError as exc:
        print(f"\nInput error: {exc}", file=sys.stderr)
        sys.exit(1)
    except RuntimeError as exc:
        print(f"\nRuntime error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
