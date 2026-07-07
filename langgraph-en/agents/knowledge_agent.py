"""KnowledgeAgent - WWTP domain-knowledge distillation.

Corresponds to autoclaudecli/.claude/agents/knowledge-agent.md.
"""
from __future__ import annotations

import config
from state import AgentState
from utils import chat, preview_inputs, strip_markdown_wrapper


SYSTEM_PROMPT = """You are a wastewater treatment (WWTP) knowledge engineer. Using the user task, raw domain knowledge, and actual data preview, generate a concise knowledge document that directly supports the current machine-learning modeling task.

# Output constraints (mandatory)
1. Do not use frontmatter; start directly with a Markdown heading.
2. Use exactly the following three sections, in this order and numbering; do not add preface, summary, appendix, references, process-overview, or variable-relationship sections:
   - `## 1. Data Variable Definitions`
   - `## 2. Target Variable Analysis`
   - `## 3. Feature Engineering Suggestions`
3. Explain only columns that actually appear in the data preview. Do not mention variables absent from the data, such as BOD, TOC, SVI, SRT, HRT, VSS, or Alkalinity.
4. Avoid generic statements such as "wastewater treatment is important for environmental protection".
5. Do not create a standalone "variable relationships" section; mention each variable's relationship direction with the target in its own definition.
6. Variable definitions may be grouped by process unit with `###` headings, and each variable should use only 1-2 sentences.
7. Keep the total length under 800 English words.
8. Use highly concise language; each point should state the physical meaning and relationship direction with the target.

# Output template (follow strictly)
```markdown
## 1. Data Variable Definitions

### [Process Unit]
- **[Column Name]**: [Physical meaning]. It is [positively related / negatively related / nonlinear] to the target because [one-sentence reason].

## 2. Target Variable Analysis

- **[Target Variable]**: [Physical meaning and typical range].
- Main drivers: [Column 1] > [Column 2] > [Column 3].
- Abnormal scenario: [conditions under which the target may spike].

## 3. Feature Engineering Suggestions

1. **[Feature type]**: [specific construction method].
2. **[Feature type]**: [specific construction method].
```

# Feature-engineering requirements
- By default this is non-time-series regression: construct five environmentally or operationally meaningful features, such as ratios, differences, or loading rates; do not construct lag or rolling-mean features.
- Use lags, sliding windows, differencing, or periodic features only for time-series tasks.

Output Markdown directly, with no surrounding explanation."""


def knowledge_agent(state: AgentState) -> dict:
    """Read raw domain knowledge and the data preview, then generate WWTPDomainKnowledge.md."""
    if not config.RAW_KNOWLEDGE_PATH.exists():
        log = list(state.get("log", []))
        log.append(f"[knowledge_agent] {config.RAW_KNOWLEDGE_PATH} does not exist; skipping domain-knowledge distillation")
        return {"knowledge_md": "", "log": log, "fatal_error": f"Domain-knowledge file is missing: {config.RAW_KNOWLEDGE_PATH}"}
    raw_knowledge = config.RAW_KNOWLEDGE_PATH.read_text(encoding="utf-8")
    preview = preview_inputs(n_rows=5)
    user_task = state.get("user_task", "(modeling task not specified)")

    user_prompt = f"""# User Task (core requirements, no more than 3 lines)
{user_task}

# Raw Domain Knowledge (RawKnowledge.md)
{raw_knowledge}

# input/ Data Preview (first 5 rows)
{preview}

Generate WWTPDomainKnowledge.md from the material above according to the output rules in the system message.
Note: explain only column names that actually appear in the data preview; output exactly three sections and keep it under 800 English words."""

    print("[knowledge_agent] Calling the LLM to distill domain knowledge; please wait...", flush=True)
    text = chat(SYSTEM_PROMPT, user_prompt)
    print("[knowledge_agent] LLM response received; writing the file...", flush=True)
    text = strip_markdown_wrapper(text)

    config.KNOWLEDGE_PATH.parent.mkdir(parents=True, exist_ok=True)
    config.KNOWLEDGE_PATH.write_text(text, encoding="utf-8")

    log = list(state.get("log", []))
    log.append(f"[knowledge_agent] Generated {config.KNOWLEDGE_PATH.name}（{len(text)} characters）")
    return {"knowledge_md": text, "log": log}
