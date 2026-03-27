# Requirement Extraction & Verification Agents

A two-agent MVP that reads a raw requirement document, produces a structured markdown specification, and then verifies the output for faithfulness against the original source.

---

## 1. Project Understanding

The provided document specifies a **visual inspection system for automated bottle defect detection** in high-volume manufacturing (food, beverage, cosmetics, pharmaceutical packaging). The system must classify each bottle image as `good`, `broken_small`, `broken_large`, or `contamination`, and optionally localize the defect region.

### What the document defines clearly

- **Project context** — why bottle inspection matters (product safety, brand reputation).
- **Inspection setup** — one bottle per RGB image, fixed camera, controlled lighting, consistent pose.
- **Normal bottle standard** — four attributes (structure, contour, surface cleanliness, appearance consistency) with a clear pass-through rule.
- **Three defect categories** — `broken_small`, `broken_large`, and `contamination`, each with a definition, typical appearance, inspection regions, and decision logic.
- **System output schema** — five fields (`defect_detected`, `defect_type`, `confidence_score`, `review_flag`, `localization`).
- **Acceptance logic** — `broken_large` is always reject; `broken_small` and `contamination` are reject unless business defines a tolerance.
- **One confirmed metric** — overall classification accuracy >= 99.9%.

### What is incomplete or ambiguous

The document explicitly marks several items as **TBD** — these are not oversights but deliberate placeholders awaiting stakeholder input:

| Open item | Source section |
|-----------|---------------|
| Measurable boundary between `broken_small` and `broken_large` | Section 4.1, 4.2 |
| Minimum defect size / visibility threshold for `contamination` | Section 4.3 |
| Single-label vs. multi-label classification policy | Section 7 |
| Confidence threshold for auto-reject vs. manual review | Section 8 |
| Per-class recall targets (`broken_large`, `broken_small`, `contamination`) | Section 6 |
| False reject rate on good bottles | Section 6 |
| Low-confidence review rate | Section 6 |
| Localization acceptance metrics (IoU, pixel precision, defect-region recall) | Section 6.1 |
| Physical size calibration (mm) vs. pixel-level rules | Section 8 |

This distinction — between what is confirmed and what is still open — is the central challenge of the assignment and the core problem this system is designed to handle.

---

## 2. MVP Design Overview

The system follows a simple **extract-then-verify** pattern with two LLM-powered agents connected in a sequential pipeline.

### Why two agents?

A single agent that both extracts and self-verifies tends to be overconfident about its own output. Splitting the work into two independent agents creates a natural quality gate: the Verification Agent has no incentive to agree with the Requirement Agent and can objectively flag gaps or fabrications.

### Requirement Agent

- Receives the raw text extracted from the input document.
- Produces a structured markdown specification organized into 10 fixed sections (Overview, Scope, Input Assumptions, Good Bottle Definition, Defect Categories, Output Format, Acceptance Criteria, Business Rules, Operational Constraints, Open Questions).
- Within each section, separates **Confirmed** requirements from **Open / TBD** items.
- The prompt explicitly prohibits inventing thresholds, filling in TBD values, or adding details not present in the source.

### Verification Agent

- Receives both the original text and the generated specification.
- Follows a 4-step procedure: completeness check, hallucination check, consistency check, and TBD/ambiguity audit.
- For the TBD audit, it enumerates every open item from the original and checks whether each was preserved, silently resolved, or dropped.
- Outputs a structured report ending with a **Final Verdict** (PASS / PASS WITH NOTES / FAIL).

### Key design decisions

| Decision | Rationale |
|----------|-----------|
| Low temperature (0.2) | Favours deterministic, faithful output over creative generation |
| Explicit delimiters around source text | Prevents the LLM from confusing document content with instructions |
| Prompts prohibit preamble/commentary | Keeps output clean and machine-parseable |
| `RuntimeError` for all failure modes | Single exception type to catch in the orchestrator |

---

## 3. Agent Workflow

```
                    ┌─────────────────────┐
                    │   Input Document    │
                    │   (PDF or Markdown) │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │   Document Loader   │
                    │   Extract raw text  │
                    └──────────┬──────────┘
                               │
                         raw_text
                               │
                    ┌──────────▼──────────┐
                    │  Requirement Agent  │
                    │                     │
                    │  - Extract facts    │
                    │  - Preserve TBDs    │
                    │  - Structure into   │
                    │    10 sections      │
                    └──────────┬──────────┘
                               │
                      refined_spec.md ──────────► outputs/refined_spec.md
                               │
              raw_text + refined_spec.md
                               │
                    ┌──────────▼──────────┐
                    │ Verification Agent  │
                    │                     │
                    │  1. Completeness    │
                    │  2. Hallucination   │
                    │  3. Consistency     │
                    │  4. TBD audit       │
                    └──────────┬──────────┘
                               │
                 verification_report.md ────────► outputs/verification_report.md
```

**Step-by-step:**

1. The user provides a PDF or Markdown file via the command line.
2. `document_loader.py` extracts the raw text (PDF pages via `pypdf`, or plain file read for `.md`).
3. The **Requirement Agent** sends the raw text to the LLM with a system prompt that enforces grounded extraction and TBD preservation. It returns a structured markdown specification.
4. The **Verification Agent** receives both the original text and the specification. It audits the spec for completeness, hallucinations, consistency, and correct TBD handling. It returns a verification report with a final verdict.
5. Both outputs are saved as markdown files to `outputs/`.

---

## 4. Tech Stack

| Component | Choice | Why |
|-----------|--------|-----|
| Language | Python 3.10+ | Standard for AI/ML prototyping; clear and readable |
| LLM interface | OpenAI API (`gpt-4o`) | Strong instruction-following; structured output quality; simple API |
| PDF parsing | `pypdf` | Lightweight, no system dependencies, pure Python |
| Configuration | `python-dotenv` | Keeps API keys out of source code |
| Package manager | `uv` | Extremely fast dependency resolution and virtual-env management |
| Orchestration | Plain Python (`app.py`) | No framework overhead — the pipeline is a simple 3-step sequence |
| Output format | Markdown | Human-readable, version-controllable, easy to diff |

**Why no agent framework (LangChain, CrewAI, etc.)?** The workflow is a straight two-step pipeline with no branching, tool use, or looping. A framework would add dependency weight and abstraction layers without providing value for this use case. Plain Python makes the control flow obvious and the code easy to explain.

---

## 5. Project Structure

```
├── app.py                          # Pipeline orchestrator (entry point)
├── pyproject.toml                  # Project metadata and dependencies (uv)
├── uv.lock                         # Reproducible dependency lockfile
├── .env.example                    # Template for API key configuration
├── .gitignore
├── README.md
│
├── agents/
│   ├── requirement_agent.py        # Calls LLM to produce refined spec
│   └── verification_agent.py       # Calls LLM to verify spec against source
│
├── services/
│   ├── document_loader.py          # PDF and Markdown text extraction
│   └── llm_client.py              # Thin OpenAI API wrapper with error handling
│
├── prompts/
│   ├── requirement_prompt.py       # System prompt for Requirement Agent
│   └── verification_prompt.py      # System prompt for Verification Agent
│
├── outputs/                        # Generated markdown outputs
│   ├── refined_spec.md
│   └── verification_report.md
│
└── sample_docs/
    └── bottle_defect_requirement.pdf
```

---

## 6. Setup and Usage

### Prerequisites

- Python 3.10 or higher
- [uv](https://docs.astral.sh/uv/) — fast Python package manager
- An OpenAI API key

### Install uv (if not already installed)

```bash
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Install dependencies

```bash
uv sync
```

This creates a virtual environment in `.venv/`, resolves all dependencies from `pyproject.toml`, and installs them. A `uv.lock` lockfile ensures reproducible builds.

### Configure

```bash
cp .env.example .env
```

Open `.env` and replace `your-api-key-here` with your OpenAI API key. You can optionally set a different model:

```
OPENAI_MODEL=gpt-4o-mini
```

### Run

```bash
uv run python app.py sample_docs/bottle_defect_requirement.pdf
```

Expected console output:

```
[1/3] Loading document: sample_docs/bottle_defect_requirement.pdf
  Extracted 4,182 characters of text.

[2/3] Running Requirement Agent ...
  Saved -> outputs/refined_spec.md

[3/3] Running Verification Agent ...
  Saved -> outputs/verification_report.md

Pipeline complete.
  Refined spec:         outputs/refined_spec.md
  Verification report:  outputs/verification_report.md
```

A Markdown input file works the same way:

```bash
uv run python app.py path/to/requirements.md
```

### Adding new dependencies

```bash
uv add <package-name>
```

---

## 7. Example Output

After running the pipeline on the provided bottle defect document, the system produces two files.

### `outputs/refined_spec.md` (excerpt)

The refined specification organizes the raw document into 10 sections. Within each section, confirmed requirements and open items are clearly separated. For example:

```markdown
# 5. Defect Categories

## 5.1 broken_small

**Definition:** Minor structural damage affecting a limited portion of the bottle.

### Confirmed
| Item | Detail |
|------|--------|
| Typical appearance | Small crack, minor edge chip, small missing fragment, or slight contour interruption |
| Inspection regions | Rim, neck, body edge, or any visible contour boundary |
| Decision rule | Classify as broken_small when visible structural damage is present but does not meet the broken_large criteria |
| Borderline handling | Send to manual review or apply conservative reject logic as defined by business |

### Open / TBD
- **Working threshold** — [TBD]. Source recommends defining with one measurable rule such as crack length, missing-area estimate, or contour-loss percentage.
```

### `outputs/verification_report.md` (excerpt)

The verification report audits every aspect of the specification and ends with a verdict:

```markdown
# 5. Ambiguities Preserved or Lost

| TBD Item | Source | Status |
|----------|--------|--------|
| broken_small working threshold | Section 4.1 | Preserved |
| broken_large severity boundary | Section 4.2 | Preserved |
| contamination working threshold | Section 4.3 | Preserved |
| Overall defect recall target | Section 6 | Preserved |
| Per-class recall targets | Section 6 | Preserved |
| False reject rate | Section 6 | Preserved |
| Localization metrics (IoU, precision, recall) | Section 6.1 | Preserved |
| Single-label vs. multi-label policy | Section 7/8 | Preserved |
| Confidence threshold for reject vs. review | Section 8 | Preserved |
| Physical size calibration requirement | Section 8 | Preserved |

# 6. Final Verdict

**PASS WITH NOTES**

The specification faithfully captures the source document's content with no
hallucinated information. All TBD items are correctly preserved. Minor
structural differences in organization do not affect accuracy.
```

> **Note:** The actual outputs will vary depending on the model used. The excerpts above illustrate the expected structure and level of detail.

---

## 8. Design Principles

| Principle | How it is enforced |
|-----------|--------------------|
| **Grounded extraction** | The Requirement Agent prompt prohibits inventing any information. Every claim must trace to a source passage. The user message wraps the document in explicit `BEGIN/END` delimiters to prevent confusion with instructions. |
| **Ambiguity preservation** | TBD items must be tagged `[TBD]`; vague items tagged `[UNCLEAR]`. The prompt requires a dedicated "Open Questions / TBD" section that consolidates all unresolved items. |
| **Hallucination detection** | The Verification Agent follows a 4-step procedure. Step 2 (hallucination check) explicitly instructs it to verify every claim in the spec against the original and flag anything unsupported — especially numeric values and decision rules. |
| **Fact / TBD separation** | Each section in the specification uses `Confirmed` and `Open / TBD` sub-headings, making it immediately visible what is implementation-ready and what still requires stakeholder input. |
