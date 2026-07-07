"""LangGraph shared state."""
from __future__ import annotations

from typing import TypedDict


class AgentState(TypedDict, total=False):
    user_task: str
    knowledge_md: str
    plan_md: str
    plan_json: dict
    model_py: str
    last_stdout: str
    last_stderr: str
    last_returncode: int
    outer_results: list[dict]
    best_val_R2: float
    final_metrics: dict
    fatal_error: str
    report_md_path: str
    report_pdf_path: str
    status: str
    log: list[str]
