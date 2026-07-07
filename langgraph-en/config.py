"""langgraph-en global configuration.

Runs by default with the AutoWWTP-ML protocol from codex-cn:
- Train/Val/Test = 8:1:1
- fixed 5 outer rounds
- select the final model using validation R2 only
- evaluate the test set only once after the final model is selected
"""
from __future__ import annotations

import os
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
INPUT_DIR = BASE_DIR / "input"
MID_DIR = BASE_DIR / "midoutput"
OUT_DIR = BASE_DIR / "output"
FIG_DIR = OUT_DIR / "figures"
MODEL_DIR = OUT_DIR / "trained_model"
PROMPT_DIR = BASE_DIR / "promptlibrary"
TASK_DIR = BASE_DIR / "task"

KNOWLEDGE_PATH = MID_DIR / "WWTPDomainKnowledge.md"
PLAN_PATH = MID_DIR / "plan.md"
PLAN_JSON_PATH = MID_DIR / "plan.json"
MODEL_PY_PATH = MID_DIR / "model.py"
METRICS_PATH = MID_DIR / "metrics.json"
TUNING_RESULTS_PATH = MID_DIR / "tuning_results.json"
GENERATE_REPORT_PY = MID_DIR / "generate_report.py"
REPORT_MD_PATH = OUT_DIR / "report.md"
REPORT_PDF_PATH = OUT_DIR / "report.pdf"
RAW_KNOWLEDGE_PATH = PROMPT_DIR / "RawKnowledge.md"
REPORT_TEMPLATE_PATH = PROMPT_DIR / "report_template.py"

# ---------------------------------------------------------------------------
# LLM configuration (currently active configuration)
# Usage: uncomment the group you want to use and comment out the others.
# Each model uses its own environment-variable name; if you insist on writing the key in this file,
# replace os.environ.get("XXX_API_KEY", "") with your key string.
# ---------------------------------------------------------------------------

# #1 opus4.7
# LLM_BASE_URL = "https://runapi.co/v1/messages"
# LLM_MODEL = "claude-opus-4-7"
# LLM_API_KEY = os.environ.get("OPUS_API_KEY", "")
# LLM_MESSAGE_CLASS = "anthropic"
# LLM_TEMPERATURE = 1.0

# #2 gpt-5.5
# LLM_BASE_URL = "https://runapi.co/v1"
# LLM_MODEL = "gpt-5.5"
# LLM_API_KEY = os.environ.get("GPT_API_KEY", "")
# LLM_MESSAGE_CLASS = "openai"
# LLM_TEMPERATURE = 1.0

# #3 gemini-3-pro
# LLM_BASE_URL = "https://runapi.co"
# LLM_MODEL = "gemini-3-pro-preview"
# LLM_API_KEY = os.environ.get("GEMINI_API_KEY", "")
# LLM_MESSAGE_CLASS = "gemini"
# LLM_TEMPERATURE = 1.0

# #4 grok-4.3
# LLM_BASE_URL = "https://runapi.co/v1"
# LLM_MODEL = "grok-4.3"
# LLM_API_KEY = os.environ.get("GROK_API_KEY", "")
# LLM_MESSAGE_CLASS = "openai"
# LLM_TEMPERATURE = 1.0

#5 kimi-k2.6
LLM_BASE_URL = "https://api.moonshot.cn/v1"
LLM_MODEL = "kimi-k2.6"
LLM_API_KEY = os.environ.get("KIMI_API_KEY", "")
LLM_MESSAGE_CLASS = "openai"
LLM_TEMPERATURE = 1.0

# #6 deepseek-v4
# LLM_BASE_URL = ""
# LLM_MODEL = "deepseek-v4-pro[1m]"
# LLM_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
# LLM_MESSAGE_CLASS = "openai"
# LLM_TEMPERATURE = 1.0

# #7 glm-5.1
# LLM_BASE_URL = ""
# LLM_MODEL = "glm-5.1"
# LLM_API_KEY = os.environ.get("GLM_API_KEY", "")
# LLM_MESSAGE_CLASS = "openai"
# LLM_TEMPERATURE = 1.0

# #8 qwen3.6-max-preview
# LLM_BASE_URL = ""
# LLM_MODEL = "qwen3.6-max-preview"
# LLM_API_KEY = os.environ.get("QWEN_API_KEY", "")
# LLM_MESSAGE_CLASS = "openai"
# LLM_TEMPERATURE = 1.0

# #9 MiniMax M2.7
# LLM_BASE_URL = ""
# LLM_MODEL = "MiniMax M2.7"
# LLM_API_KEY = os.environ.get("MINIMAX_API_KEY", "")
# LLM_MESSAGE_CLASS = "openai"
# LLM_TEMPERATURE = 1.0

# #10 doubao-seed-2.0-pro
# LLM_BASE_URL = ""
# LLM_MODEL = "doubao-seed-2.0-pro"
# LLM_API_KEY = os.environ.get("DOUBAO_API_KEY", "")
# LLM_MESSAGE_CLASS = "openai"
# LLM_TEMPERATURE = 1.0

# #11 ernie-4.5
# LLM_BASE_URL = ""
# LLM_MODEL = "ernie-4.5"
# LLM_API_KEY = os.environ.get("ERNIE_API_KEY", "")
# LLM_MESSAGE_CLASS = "openai"
# LLM_TEMPERATURE = 1.0

# #12 mimo-v2.5-pro
# LLM_BASE_URL = ""
# LLM_MODEL = "mimo-v2.5-pro"
# LLM_API_KEY = os.environ.get("MIMO_API_KEY", "")
# LLM_MESSAGE_CLASS = "openai"
# LLM_TEMPERATURE = 1.0

PYTHON_EXEC = os.environ.get("AUTOWWTP_PYTHON_EXEC", sys.executable or "python")
OUTER_TUNE_ROUNDS = int(os.environ.get("AUTOWWTP_OUTER_TUNE_ROUNDS", "5"))

HITL_AFTER_KNOWLEDGE = os.environ.get("AUTOWWTP_HITL_KNOWLEDGE", "0") == "1"
HITL_AFTER_PLAN = os.environ.get("AUTOWWTP_HITL_PLAN", "0") == "1"
HITL_AFTER_REPORT = os.environ.get("AUTOWWTP_HITL_REPORT", "0") == "1"


def ensure_dirs() -> None:
    for p in [MID_DIR, OUT_DIR, FIG_DIR, MODEL_DIR]:
        p.mkdir(parents=True, exist_ok=True)


def check_api_key() -> None:
    if not LLM_API_KEY:
        raise SystemExit(
            "API key is not set. Please set the environment variable for the currently active model block, or in the active block of config.py "
            "change LLM_API_KEY to your key.\n"
            "Current default Kimi example: PowerShell: $env:KIMI_API_KEY='your_key'"
        )


def _build_openai(base_url: str, api_key: str, model: str, temperature: float):
    from langchain_openai import ChatOpenAI

    kwargs = {
        "api_key": api_key,
        "model": model,
        "temperature": temperature,
        "timeout": 600,
        "max_retries": 2,
    }
    if base_url:
        kwargs["base_url"] = base_url
    return ChatOpenAI(**kwargs)


def _build_anthropic(base_url: str, api_key: str, model: str, temperature: float):
    from langchain_anthropic import ChatAnthropic

    kwargs = {
        "api_key": api_key,
        "model": model,
        "temperature": temperature,
        "timeout": 600,
        "max_retries": 2,
    }
    if base_url:
        url = base_url.removesuffix("/messages").removesuffix("/v1")
        kwargs["anthropic_api_url"] = url
    return ChatAnthropic(**kwargs)


def _build_gemini(base_url: str, api_key: str, model: str, temperature: float):
    from langchain_google_genai import ChatGoogleGenerativeAI

    kwargs = {
        "google_api_key": api_key,
        "model": model,
        "temperature": temperature,
        "timeout": 600,
        "max_retries": 2,
    }
    if base_url:
        kwargs["client_options"] = {"api_endpoint": base_url}
    return ChatGoogleGenerativeAI(**kwargs)


_llm_cache: dict[float, object] = {}


def get_llm(temperature: float | None = None):
    t = LLM_TEMPERATURE if temperature is None else temperature
    if t in _llm_cache:
        return _llm_cache[t]

    if LLM_MESSAGE_CLASS == "openai":
        llm = _build_openai(LLM_BASE_URL, LLM_API_KEY, LLM_MODEL, t)
    elif LLM_MESSAGE_CLASS == "anthropic":
        llm = _build_anthropic(LLM_BASE_URL, LLM_API_KEY, LLM_MODEL, t)
    elif LLM_MESSAGE_CLASS == "gemini":
        llm = _build_gemini(LLM_BASE_URL, LLM_API_KEY, LLM_MODEL, t)
    else:
        raise ValueError(f"Unsupported AUTOWWTP_MESSAGE_CLASS: {LLM_MESSAGE_CLASS}")

    _llm_cache[t] = llm
    return llm
