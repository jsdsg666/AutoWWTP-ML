"""AnalysisAgent - comprehensive analysis-report generation.

Corresponds to autoclaudecli/.claude/agents/analysis-agent.md.
Reads promptlibrary/report_template.py, uses the LLM to write AGENT_FILL_* variables that replace template placeholders,
saves the result to midoutput/generate_report.py, then runs it to produce output/report.md / output/report.pdf.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import config
from state import AgentState
from utils import chat, run_python


# Placeholder variables to be filled in the template
FILL_VARS = [
    "AGENT_FILL_OVERVIEW",
    "AGENT_FILL_DATA_SOURCE",
    "AGENT_FILL_PREPROCESS",
    "AGENT_FILL_MODEL_REASON",
    "AGENT_FILL_METRICS_INTERPRET",
    "AGENT_FILL_FIG1_ANALYSIS",
    "AGENT_FILL_FIG2_ANALYSIS",
    "AGENT_FILL_FIG3_ANALYSIS",
    "AGENT_FILL_FIG4_ANALYSIS",
    "AGENT_FILL_FIG5_ANALYSIS",
    "AGENT_FILL_CONCLUSION_USABILITY",
    "AGENT_FILL_CONCLUSION_SUGGESTIONS",
    "AGENT_FILL_CONCLUSION_FUTURE",
]


SYSTEM_PROMPT = """You are the AnalysisAgent of AutoWWTP-ML, a technical-report writer and WWTP domain analyst.

You will receive descriptions of the 13 `AGENT_FILL_*` placeholders in the template, plus the current plan.json / plan.md / metrics.json / data_info.json / code_feature_cols.json content. For each `AGENT_FILL_*`, write 2-5 professional, concise English analysis sentences for engineering readers.

# Output format (mandatory)
Output only one JSON object. Keys must be `AGENT_FILL_OVERVIEW`, `AGENT_FILL_DATA_SOURCE`, `AGENT_FILL_PREPROCESS`, `AGENT_FILL_MODEL_REASON`, `AGENT_FILL_METRICS_INTERPRET`, `AGENT_FILL_FIG1_ANALYSIS`, `AGENT_FILL_FIG2_ANALYSIS`, `AGENT_FILL_FIG3_ANALYSIS`, `AGENT_FILL_FIG4_ANALYSIS`, `AGENT_FILL_FIG5_ANALYSIS`, `AGENT_FILL_CONCLUSION_USABILITY`, `AGENT_FILL_CONCLUSION_SUGGESTIONS`, and `AGENT_FILL_CONCLUSION_FUTURE`; values must be the English analysis text for the corresponding location and must not include the placeholder markers themselves.

Requirements:
- Each paragraph must contain 2-5 sentences, be professional, and state conclusions directly.
- Interpret metrics by Train/Val/Test. The fixed 5 outer rounds select the final model only by validation R2.
- Do not describe the test set as participating in training, tuning, model selection, fallback, or outer iteration.
- Do not mention cross-validation or CV; this workflow uses Train/Val/Test=8:1:1.
- Return no extra explanations, prefaces, or code fences; output only a JSON object parseable by json.loads.
- Use standard double-quoted JSON; single quotes are forbidden.
- If a string needs a newline, use \\n."""


def _read_optional_json(p: Path) -> dict:
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _build_fill_prompt(state: AgentState) -> str:
    plan_md = state.get("plan_md") or (config.PLAN_PATH.read_text(encoding="utf-8") if config.PLAN_PATH.exists() else "")
    plan_json = state.get("plan_json") or _read_optional_json(config.PLAN_JSON_PATH)
    metrics = _read_optional_json(config.METRICS_PATH)
    data_info = _read_optional_json(config.MID_DIR / "data_info.json")
    code_feat = _read_optional_json(config.MID_DIR / "code_feature_cols.json")
    tuning_results = _read_optional_json(config.TUNING_RESULTS_PATH)
    outer_results = state.get("outer_results", [])

    return f"""# plan.json
```json
{json.dumps(plan_json, ensure_ascii=False, indent=2)}
```

# plan.md
{plan_md[:6000]}

# metrics.json
```json
{json.dumps(metrics, ensure_ascii=False, indent=2)}
```

# data_info.json
```json
{json.dumps(data_info, ensure_ascii=False, indent=2)}
```

# code_feature_cols.json
```json
{json.dumps(code_feat, ensure_ascii=False, indent=2)}
```

# tuning_results.json
```json
{json.dumps(tuning_results, ensure_ascii=False, indent=2)[:6000]}
```

# Fixed 5-round outer results
```json
{json.dumps(outer_results, ensure_ascii=False, indent=2)}
```

Following the system message, output a JSON object containing the 13 `AGENT_FILL_*` keys."""


_JSON_FENCE_RE = re.compile(r"```(?:json)?\s*\n(.*?)```", flags=re.DOTALL | re.IGNORECASE)


def _parse_json_loose(text: str) -> dict:
    text = text.strip()
    # Prefer extracting ```json ... ```
    m = _JSON_FENCE_RE.search(text)
    if m:
        text = m.group(1).strip()
    # Find the first { and locate the matching } by brace matching
    first = text.find("{")
    if first < 0:
        raise ValueError("No '{' found in JSON")
    depth = 0
    end = first
    in_string = False
    escape_next = False
    for i in range(first, len(text)):
        c = text[i]
        if escape_next:
            escape_next = False
            continue
        if c == '\\' and in_string:
            escape_next = True
            continue
        if c == '"' and not escape_next:
            in_string = not in_string
            continue
        if in_string:
            continue
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    return json.loads(text[first:end])


def _patch_template(template_text: str, fill_dict: dict) -> str:
    """Replace template placeholders of the form ``AGENT_FILL_X = '''...'''`` with real text."""
    out = template_text
    for var in FILL_VARS:
        value = fill_dict.get(var, "")
        if not isinstance(value, str):
            value = str(value)
        # Prevent triple quotes from breaking Python string delimiters by replacing runs of 3+ double quotes with one
        safe = value.replace('"""', '"')
        # Escape backslashes so sequences such as \n and \t are not consumed by the Python interpreter
        safe = safe.replace("\\", "\\\\")
        # Use a raw-string regex to replace the triple-quoted assignment for var
        pattern = re.compile(
            rf'^{var}\s*=\s*"""[\s\S]*?"""',
            flags=re.MULTILINE,
        )
        replacement = f'{var} = """{safe}"""'
        out, n = pattern.subn(replacement, out, count=1)
        if n == 0:
            # Fallback: if the template does not contain this variable, skip it
            continue
    return out


def analysis_agent(state: AgentState) -> dict:
    """Generate generate_report.py and execute it."""
    template_text = config.REPORT_TEMPLATE_PATH.read_text(encoding="utf-8")

    user_prompt = _build_fill_prompt(state)
    raw = chat(SYSTEM_PROMPT, user_prompt)

    log = list(state.get("log", []))
    if not raw or not raw.strip():
        log.append("[analysis_agent] [WARN] LLM returned an empty response; using the template default placeholder text")
        raw = "{}"
    try:
        fills = _parse_json_loose(raw)
    except Exception as e:
        log.append(f"[analysis_agent] Failed to parse LLM JSON output: {e}; using template default placeholder text")
        fills = {}

    # Ensure all keys have values; fill missing keys with default text and coerce non-strings
    for var in FILL_VARS:
        if var not in fills or not fills[var]:
            fills[var] = f"({var} was not generated by the AnalysisAgent)"
        elif not isinstance(fills[var], str):
            fills[var] = str(fills[var])

    patched = _patch_template(template_text, fills)
    config.GENERATE_REPORT_PY.write_text(patched, encoding="utf-8")
    log.append(f"[analysis_agent] Generated {config.GENERATE_REPORT_PY.relative_to(config.BASE_DIR)}")

    # Run generate_report.py
    fatal_error = ""
    try:
        rc, out, err = run_python(config.GENERATE_REPORT_PY, cwd=config.BASE_DIR, timeout=600)
        log.append(f"[analysis_agent] generate_report.py return code {rc}")
        if rc != 0:
            log.append(f"[analysis_agent] stderr tail: {err[-500:]}")
            fatal_error = f"generate_report.py failed: {err[-500:]}"
    except Exception as e:
        log.append(f"[analysis_agent] Failed to run generate_report.py: {e}")
        fatal_error = f"generate_report.py execution failed: {e}"

    # Verify whether report files were actually generated
    md_exists = config.REPORT_MD_PATH.exists()
    pdf_exists = config.REPORT_PDF_PATH.exists()
    if md_exists:
        log.append(f"[analysis_agent] Report generated: {config.REPORT_MD_PATH}")
    else:
        log.append(f"[analysis_agent] [WARN] report.md not generated")
        fatal_error = fatal_error or "report.md was not generated"
    if pdf_exists:
        log.append(f"[analysis_agent] PDF generated: {config.REPORT_PDF_PATH}")
    else:
        log.append(f"[analysis_agent] [WARN] report.pdf not generated")
        fatal_error = fatal_error or "report.pdf was not generated"

    result = {
        "report_md_path": str(config.REPORT_MD_PATH) if md_exists else "",
        "report_pdf_path": str(config.REPORT_PDF_PATH) if pdf_exists else "",
        "log": log,
    }
    if fatal_error:
        result["fatal_error"] = fatal_error
        result["status"] = "failed"
    return result
