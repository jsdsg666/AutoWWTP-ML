"""PlanAgent: generate plan.md for the codex-cn protocol and write the machine interface plan.json."""
from __future__ import annotations

import ast
import json
import re

import pandas as pd

import config
from state import AgentState
from utils import chat, strip_markdown_wrapper


SYSTEM_PROMPT = """You are the PlanAgent of the AutoWWTP-ML system. You only generate midoutput/plan.md; you do not run modeling or write the report.

# Fixed protocol
1. The output must start directly with `# Plan: ...`; do not use YAML frontmatter.
2. Use exactly eight level-2 headings, in this fixed order:
   `## 1. Problem Definition`
   `## 2. Model Selection`
   `## 3. Data Preprocessing`
   `## 4. Feature Engineering`
   `## 5. Data Split`
   `## 6. Model Training`
   `## 7. Model Evaluation`
   `## 8. Plot Analysis`
3. Use Train/Val/Test=8:1:1. Time-series data with a temporal order and intended for future prediction should be split chronologically, whereas conventional data without temporal dependencies and assumed to be independently and identically distributed (i.i.d.) should be split randomly.
4. Cross-validation is forbidden. Train fits candidate models, Val selects hyperparameters and drives the fixed 5 outer rounds, and Test is evaluated only once at the end.
5. `## 6. Model Training` must contain this sentence verbatim:
`Train candidate models on the training set, select hyperparameters on the validation set, and use validation performance as the only model-selection basis for the fixed 5 outer iterations; no fixed R2 pass threshold is set in the outer loop, no early stop is triggered when any round reaches a specified R2, and after all 5 rounds the model with the highest historical val_R2 is selected as the final candidate; the test set is evaluated only once after the final model is determined and never participates in training, tuning, fallback, or outer iteration; this workflow does not use cross-validation.`
6. Under Step 6, include a Python code block that defines only `param_grid = {...}`. Each `model.py --tune` call may try at most 5 candidate combinations.
7. Step 1 must list:
   `Feature variables: N variables: [name1, name2, ...]`
   `Target variables: M variables: [name1, ...]`
   `Excluded same-stage variables: X variables: [name list], reason: ...`
8. Feature variables = data columns - time column - target column - non-target EFF-* same-stage effluent variables. Do not omit any variable and do not write "etc.".
9. The figures are fixed as fig1 predicted vs actual, fig2 residual, fig3 train/val/test R2, fig4 SHAP bar, and fig5 SHAP beeswarm.

# Model short names
LinearRegression, Ridge, Lasso, ElasticNet, PLSR, SVR, KNN, DecisionTree, RandomForest, ExtraTrees,
AdaBoost, GBR, XGBoost, LightGBM, CatBoost, GPR, MLP, DNN, RNN, LSTM, BiLSTM, GRU,
AR, MA, ARMA, ARIMA, SARIMA, VAR.

Output the plan.md content directly, with no explanation."""


MODEL_ALIASES = [
    ("LinearRegression", ["linear regression", "linearregression", "linear regression"]),
    ("Ridge", ["ridge", "ridge regression"]),
    ("Lasso", ["lasso"]),
    ("ElasticNet", ["elastic net", "elasticnet"]),
    ("PLSR", ["plsr", "partial least squares"]),
    ("SVR", ["svr", "support vector regression"]),
    ("KNN", ["knn", "k-nearest"]),
    ("DecisionTree", ["decision tree"]),
    ("RandomForest", ["random forest", "randomforest"]),
    ("ExtraTrees", ["extra trees", "extratrees"]),
    ("AdaBoost", ["adaboost"]),
    ("GBR", ["gradient boosting", "gbr"]),
    ("XGBoost", ["xgboost"]),
    ("LightGBM", ["lightgbm"]),
    ("CatBoost", ["catboost"]),
    ("GPR", ["gpr", "gaussian process"]),
    ("MLP", ["mlp"]),
    ("DNN", ["dnn", "deep neural network"]),
    ("BiLSTM", ["bilstm", "bidirectional lstm"]),
    ("LSTM", ["lstm"]),
    ("RNN", ["rnn"]),
    ("GRU", ["gru"]),
    ("SARIMA", ["sarima"]),
    ("ARIMA", ["arima"]),
    ("ARMA", ["arma"]),
    ("VAR", ["var"]),
    ("AR", ["autoregressive", " ar "]),
    ("MA", ["moving average", " ma "]),
]

SEQUENCE_MODELS = {"RNN", "LSTM", "BiLSTM", "GRU", "AR", "MA", "ARMA", "ARIMA", "SARIMA", "VAR"}

DEFAULT_PARAM_GRIDS = {
    "LinearRegression": {"fit_intercept": [True, False], "positive": [False, True]},
    "Ridge": {"alpha": [0.01, 0.1, 1.0, 10.0, 100.0]},
    "Lasso": {"alpha": [0.001, 0.01, 0.1, 1.0, 10.0]},
    "ElasticNet": {"alpha": [0.001, 0.01, 0.1, 1.0, 10.0], "l1_ratio": [0.1, 0.3, 0.5, 0.7, 0.9]},
    "PLSR": {"n_components": [2, 3, 4, 5, 8]},
    "SVR": {"C": [0.1, 1, 10, 100, 300], "epsilon": [0.01, 0.05, 0.1, 0.2, 0.5], "gamma": ["scale", "auto"]},
    "KNN": {"n_neighbors": [3, 5, 7, 9, 11], "weights": ["uniform", "distance"]},
    "DecisionTree": {"max_depth": [None, 5, 10, 20, 30], "min_samples_split": [2, 5, 10, 20, 50]},
    "RandomForest": {"n_estimators": [100, 200, 300, 500, 800], "max_depth": [None, 5, 10, 20, 30], "min_samples_split": [2, 5, 10]},
    "ExtraTrees": {"n_estimators": [100, 200, 300, 500, 800], "max_depth": [None, 5, 10, 20, 30], "min_samples_split": [2, 5, 10]},
    "AdaBoost": {"n_estimators": [50, 100, 150, 200, 300], "learning_rate": [0.01, 0.05, 0.1, 0.5, 1.0]},
    "GBR": {"n_estimators": [100, 200, 300, 500, 800], "learning_rate": [0.01, 0.03, 0.05, 0.1, 0.2], "max_depth": [2, 3, 4, 5, 7]},
    "XGBoost": {"n_estimators": [100, 200, 300, 500, 800], "learning_rate": [0.01, 0.03, 0.05, 0.1, 0.2], "max_depth": [2, 3, 4, 5, 7]},
    "LightGBM": {"n_estimators": [100, 200, 300, 500, 800], "learning_rate": [0.01, 0.03, 0.05, 0.1, 0.2], "max_depth": [-1, 3, 5, 7, 10]},
    "CatBoost": {"n_estimators": [100, 200, 300, 500, 800], "learning_rate": [0.01, 0.03, 0.05, 0.1, 0.2], "max_depth": [2, 3, 4, 5, 7]},
    "GPR": {"alpha": [1e-10, 1e-6, 1e-4, 1e-2, 1e-1]},
    "MLP": {"hidden_layer_sizes": [(50,), (100,), (50, 50), (100, 50), (100, 100)], "alpha": [0.0001, 0.001, 0.01], "learning_rate_init": [0.0005, 0.001, 0.005]},
    "DNN": {"hidden_layer_sizes": [(64, 32), (128, 64), (128, 64, 32), (256, 128), (256, 128, 64)], "alpha": [0.0001, 0.001, 0.01], "learning_rate_init": [0.0005, 0.001, 0.005]},
    "RNN": {"window_size": [3, 5, 7, 10, 14], "hidden_size": [16, 32, 64], "num_layers": [1, 2], "lr": [0.001, 0.003], "epochs": [30]},
    "LSTM": {"window_size": [3, 5, 7, 10, 14], "hidden_size": [16, 32, 64], "num_layers": [1, 2], "lr": [0.001, 0.003], "epochs": [30]},
    "BiLSTM": {"window_size": [3, 5, 7, 10, 14], "hidden_size": [16, 32, 64], "num_layers": [1, 2], "lr": [0.001, 0.003], "epochs": [30]},
    "GRU": {"window_size": [3, 5, 7, 10, 14], "hidden_size": [16, 32, 64], "num_layers": [1, 2], "lr": [0.001, 0.003], "epochs": [30]},
    "AR": {"lags": [1, 2, 3, 5, 7]},
    "MA": {"q": [1, 2, 3, 5, 7]},
    "ARMA": {"p": [1, 2, 3], "q": [1, 2, 3]},
    "ARIMA": {"p": [1, 2, 3], "d": [0, 1], "q": [1, 2, 3]},
    "SARIMA": {"p": [1, 2], "d": [0, 1], "q": [1, 2], "seasonal_p": [0, 1], "seasonal_d": [0, 1], "seasonal_q": [0, 1], "seasonal_period": [12, 24]},
    "VAR": {"lags": [1, 2, 3, 5, 7]},
}


def _read_input_frame(n_rows: int | None = None) -> tuple[str, pd.DataFrame]:
    files = sorted(config.INPUT_DIR.glob("*.xlsx"))
    if not files:
        raise FileNotFoundError("No .xlsx file found under input/")
    path = files[0]
    df = pd.read_excel(path, nrows=n_rows)
    return path.name, df


def _input_preview() -> str:
    try:
        path_name, df = _read_input_frame(n_rows=5)
    except Exception as e:
        return f"Read failed：{e}"
    return f"File：{path_name}\nColumns：{list(df.columns)}\nFirst 5 rows：\n{df.to_string(index=False)}"


def _detect_target(user_task: str, columns: list[str]) -> str:
    text = user_task.lower()
    mapping = [
        ("EFF-COD", ["eff-cod", "cod", "chemical oxygen demand"]),
        ("EFF-TN", ["eff-tn", "total nitrogen", " tn"]),
        ("EFF-AN", ["eff-an", "ammonia nitrogen", "ammonia", "nh3", " an"]),
    ]
    for col, keys in mapping:
        if col in columns and any(k in text for k in keys):
            return col
    eff_cols = [c for c in columns if c.startswith("EFF-")]
    return eff_cols[0] if eff_cols else columns[-1]


def _detect_model(user_task: str) -> str:
    text = f" {user_task.lower()} "
    for model, aliases in MODEL_ALIASES:
        if any(alias in text for alias in aliases):
            return model
    return "RandomForest"


def _detect_time_col(columns: list[str]) -> str | None:
    for col in columns:
        if col.lower() in {"time", "date", "datetime", "timestamp"}:
            return col
    return None


def _extract_param_grid(plan_text: str, fallback_model: str) -> dict:
    m = re.search(r"param_grid\s*=\s*(\{[\s\S]*?\})", plan_text)
    if m:
        try:
            value = ast.literal_eval(m.group(1))
            if isinstance(value, dict) and value:
                return value
        except Exception:
            pass
    return DEFAULT_PARAM_GRIDS.get(fallback_model, {"fit_intercept": [True, False]})


def _build_plan_json(user_task: str, plan_text: str) -> dict:
    path_name, df = _read_input_frame(n_rows=None)
    columns = [str(c) for c in df.columns]
    time_col = _detect_time_col(columns)
    target_col = _detect_target(user_task, columns)
    leak_cols = [c for c in columns if c.startswith("EFF-") and c != target_col]
    feature_cols = [c for c in columns if c != time_col and c != target_col and c not in leak_cols]
    model_type = _detect_model(user_task)
    split_strategy = "time_order" if model_type in SEQUENCE_MODELS else "random"
    param_grid = _extract_param_grid(plan_text, model_type)
    return {
        "schema_version": 1,
        "user_task": user_task,
        "input_file": path_name,
        "time_col": time_col,
        "target_col": target_col,
        "feature_cols": feature_cols,
        "excluded_leak_cols": leak_cols,
        "model_type": model_type,
        "split_ratio": [0.8, 0.1, 0.1],
        "split_strategy": split_strategy,
        "split_random_state": 42,
        "outer_tune_rounds": config.OUTER_TUNE_ROUNDS,
        "max_trials_per_tune": 5,
        "param_grid": param_grid,
        "protocol": {
            "selection_metric": "val.R2",
            "test_policy": "final_test_only",
            "cross_validation": False,
        },
    }


def plan_agent(state: AgentState) -> dict:
    knowledge = state.get("knowledge_md")
    if not knowledge and config.KNOWLEDGE_PATH.exists():
        knowledge = config.KNOWLEDGE_PATH.read_text(encoding="utf-8")
    user_task = state.get("user_task", "(modeling task not specified)")

    user_prompt = f"""# User Task
{user_task}

# Data Preview
{_input_preview()}

# Refined Domain Knowledge
{knowledge or "(none)"}

Generate an 8-step plan.md that strictly follows the system message."""

    print("[plan_agent] Generating the Train/Val/Test protocol plan...", flush=True)
    text = strip_markdown_wrapper(chat(SYSTEM_PROMPT, user_prompt))
    plan_json = _build_plan_json(user_task, text)
    config.PLAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    config.PLAN_PATH.write_text(text, encoding="utf-8")
    config.PLAN_JSON_PATH.write_text(json.dumps(plan_json, ensure_ascii=False, indent=2), encoding="utf-8")

    log = list(state.get("log", []))
    log.append(
        f"[plan_agent] Generated {config.PLAN_PATH.name} and {config.PLAN_JSON_PATH.name}"
        f"(model={plan_json['model_type']}, target={plan_json['target_col']}, features={len(plan_json['feature_cols'])})"
    )
    return {"plan_md": text, "plan_json": plan_json, "log": log}
