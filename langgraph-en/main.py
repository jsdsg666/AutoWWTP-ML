"""langgraph-en CLI.

Usage:
    python run_cli.py

Normal input is handled as chat. Inputs containing "Modeling using AutoWWTP-ML"
automatically start the AutoWWTP-ML multi-agent workflow.
"""
from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path

import config
from orchestration_agent import build_graph
from utils import chat, get_token_stats, reset_token_stats


CHAT_SYSTEM_PROMPT = """You are the langgraph-en CLI assistant. For normal chat, answer concisely in English.
When the user explicitly enters "Modeling using AutoWWTP-ML", the CLI will switch to the multi-agent workflow automatically, so do not pretend that modeling has already been executed during normal chat."""

MODELING_PATTERNS = [
    r"Modeling using AutoWWTP-ML",
]


def is_modeling_intent(text: str) -> bool:
    return any(re.search(p, text, flags=re.IGNORECASE) for p in MODELING_PATTERNS)


def expand_task_reference(text: str) -> str:
    """Expand a taskN reference into its task description so agents receive only the requested task."""
    m = re.search(r"\btask(?:\s*[/\\]\s*task)?\s*(\d+)(?:\.md)?\b", text, flags=re.IGNORECASE)
    if not m:
        return text
    task_no = int(m.group(1))
    task_path = config.TASK_DIR / f"task{task_no}.md"
    if not task_path.exists():
        return f"{text}\n\n[Warning] {task_path.name} was not found. Please check the task number."
    task_text = task_path.read_text(encoding="utf-8").strip()
    first_line = next((line.strip() for line in task_text.splitlines() if line.strip()), task_text)
    return f"{first_line}\n\nSource task file: {task_path.name}"


def run_modeling(user_text: str) -> int:
    config.check_api_key()
    config.ensure_dirs()
    reset_token_stats()

    task_text = expand_task_reference(user_text)
    print("\n[AutoWWTP-ML] Modeling intent detected. Starting the multi-agent workflow.")
    print(f"[AutoWWTP-ML] Task: {task_text}\n")
    print("Multi-agent modeling is running. Please keep this process open.")
    print("Wait until the workflow completes; a completion message will be shown.\n")

    start = time.perf_counter()
    try:
        graph = build_graph()
        final = graph.invoke({"user_task": task_text, "log": []}, config={"recursion_limit": 80})
        elapsed = time.perf_counter() - start
        tokens = get_token_stats()

        print("\n========== Orchestration Log ==========")
        for line in final.get("log", []):
            print(line)
        print("\n========== Task Statistics ==========")
        print(f"Status: {final.get('status')}")
        print(f"Elapsed time: {elapsed:.2f} seconds")
        print(f"Input tokens: {tokens['input_tokens']}")
        print(f"Output tokens: {tokens['output_tokens']}")

        if final.get("fatal_error"):
            print(f"\n[FATAL] {final['fatal_error']}")
            return 1
        return 0
    finally:
        print("\nMulti-agent modeling has finished")


def run_chat(user_text: str) -> None:
    config.check_api_key()
    answer = chat(CHAT_SYSTEM_PROMPT, user_text)
    print(answer)


def main() -> int:
    ap = argparse.ArgumentParser(description="langgraph-en AutoWWTP-ML CLI")
    ap.add_argument("-m", "--message", help="Single input; omit it to enter interactive mode")
    args = ap.parse_args()

    if args.message:
        text = args.message.strip()
        if is_modeling_intent(text):
            return run_modeling(text)
        run_chat(text)
        return 0

    print("=" * 70)
    print("langgraph-en CLI is running. Normal input = chat; input containing 'Modeling using AutoWWTP-ML' = multi-agent modeling.")
    print("Enter exit / quit to finish.")
    print("=" * 70)

    while True:
        try:
            text = input("\nYou> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExited.")
            return 0

        if not text:
            continue
        if text.lower() in {"exit", "quit", "q"}:
            print("Exited.")
            return 0
        if is_modeling_intent(text):
            run_modeling(text)
        else:
            run_chat(text)


if __name__ == "__main__":
    sys.exit(main())
