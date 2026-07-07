"""ModelingAgent: generate model.py supporting --tune / --final-test from plan.md."""
from __future__ import annotations

import json
import subprocess

import config
from state import AgentState
from utils import chat, strip_code_fence


SYSTEM_PROMPT = r"""You are the ModelingAgent of the AutoWWTP-ML system. You only generate midoutput/model.py; you do not execute full training or generate the report.

# Immutable protocol
1. model.py must support two modes:
   - `--tune`: read data, preprocess, engineer features, split Train/Val/Test=8:1:1, train at most 5 candidate hyperparameter combinations, use Val only to select the round's best_combo, and save model.pkl, optional scaler.pkl, tuning_results.json, metrics.json, y_pred_train.npy, and y_pred_val.npy. Do not evaluate TestData and do not generate True.xlsx/Predict.xlsx.
   - `--final-test`: load the final model.pkl/scaler.pkl, evaluate Train/Val/Test once each, and write the final metrics.json, True.xlsx, Predict.xlsx, and 5 figures. This is the only mode allowed to evaluate TestData.
2. The fixed 5 outer rounds are controlled by LangGraph; do not write the outer loop inside model.py.
3. The outer loop does not use a fixed R2 pass threshold. Each round and the global selection use only validation R2. Never use test R2 for training, tuning, fallback, candidate selection, or outer iteration.
4. Cross-validation is forbidden, and cv_results.json / training_history.json must not be generated.
5. All paths must be relative to the project root and use pathlib.Path. Do not use os.chdir or hard-coded absolute paths.

# Required reading/parsing
- Prefer `midoutput/plan.json` as the machine interface. Never hard-parse feature columns, target columns, model names, or param_grid from plan.md.
- `plan.json` fields include: input_file, time_col, target_col, feature_cols, excluded_leak_cols, model_type, split_ratio, split_strategy, split_random_state, outer_tune_rounds, max_trials_per_tune, param_grid, protocol.
- `plan.md` is human-readable only. If plan.json is missing or required fields are absent, raise a clear exception.

# Data and artifacts
- Input data: the first valid sheet of the first .xlsx under input/ in lexicographic order.
- midoutput/RawData.xlsx
- midoutput/DataFeatureEngineering.xlsx
- midoutput/TrainData.xlsx, ValData.xlsx, TestData.xlsx
- midoutput/data_info.json, including time_col, target_col, feature_cols, train_shape, val_shape, test_shape, split_ratio, model_type
- output/trained_model/model.pkl, and scaler.pkl when needed
- midoutput/tuning_results.json: params, train metrics, and val metrics for each trial
- midoutput/metrics.json:
  the --tune stage may contain only train, val, and best_combo, with no test
  the --final-test stage contains train, val, test, and best_combo
- midoutput/True.xlsx and Predict.xlsx: generated only by --final-test, storing test-set true values and predictions

# Model support
You must support the canonical model short names that may appear in the plan:
LinearRegression, Ridge, Lasso, ElasticNet, PLSR, SVR, KNN, DecisionTree, RandomForest, ExtraTrees,
AdaBoost, GBR, XGBoost, LightGBM, CatBoost, GPR, MLP, DNN, RNN, LSTM, BiLSTM, GRU,
AR, MA, ARMA, ARIMA, SARIMA, VAR.
When a third-party package is missing, provide a reasonable fallback and record fallback_from in midoutput/model_info.json.

# scaler rules
Ridge/Lasso/ElasticNet/PLSR/SVR/KNN/GPR/MLP/DNN/RNN/LSTM/BiLSTM/GRU/AR/MA/ARMA/ARIMA/SARIMA/VAR require a scaler.
The scaler must be fit on TrainData only, then used to transform Val/Test.

# Plots
--final-test must generate:
- output/figures/fig1_predicted_vs_actual.png
- output/figures/fig2_residual_distribution.png
- output/figures/fig3_train_val_test_r2.png
- output/figures/fig4_shap_bar.png
- output/figures/fig5_shap_beeswarm.png
fig4/fig5 must be generated from real SHAP values using the shap package. If SHAP fails, raise an error; do not impersonate SHAP with coefficients, correlations, built-in importance, or permutation importance.

# Output format
Output only the complete Python script wrapped in ```python ... ```. The first line of the script must be `# midoutput/model.py`.
If you need to write a regular expression, ensure the string is closed on the same line; do not generate code that starts `re.findall(r'` and then breaks the line.
"""


def _compile_model_py() -> tuple[int, str]:
    proc = subprocess.run(
        [config.PYTHON_EXEC, "-m", "py_compile", str(config.MODEL_PY_PATH)],
        cwd=str(config.BASE_DIR),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return proc.returncode, (proc.stderr or proc.stdout or "")


def modeling_agent(state: AgentState) -> dict:
    plan_text = state.get("plan_md")
    if not plan_text and config.PLAN_PATH.exists():
        plan_text = config.PLAN_PATH.read_text(encoding="utf-8")
    plan_json = state.get("plan_json")
    if not plan_json and config.PLAN_JSON_PATH.exists():
        plan_json = json.loads(config.PLAN_JSON_PATH.read_text(encoding="utf-8"))

    user_prompt = f"""# Current plan.json (must be the only machine interface)
```json
{json.dumps(plan_json or {}, ensure_ascii=False, indent=2)}
```

# Current plan.md (for explanation only; do not hard-parse fields from it)
{plan_text or "(missing)"}

# Project directories
- Data: input/ExampledData.xlsx
- Intermediate artifacts: midoutput/
- Model: output/trained_model/
- Figures: output/figures/

Generate midoutput/model.py according to the system message. model.py must read midoutput/plan.json and use its fields to drive data columns, model type, splitting, and parameter grid."""

    log = list(state.get("log", []))
    code = ""
    compile_msg = ""

    for attempt in range(1, 4):
        tag = "Generated" if attempt == 1 else f"Repair attempt {attempt - 1}"
        print(f"[modeling_agent] Running {tag} model.py...", flush=True)
        raw = chat(SYSTEM_PROMPT, user_prompt)
        code = strip_code_fence(raw, language="python")
        config.MODEL_PY_PATH.parent.mkdir(parents=True, exist_ok=True)
        config.MODEL_PY_PATH.write_text(code, encoding="utf-8")

        rc, compile_msg = _compile_model_py()
        if rc == 0:
            log.append(f"[modeling_agent] {tag} and passed syntax check for {config.MODEL_PY_PATH.name}({len(code)} characters)")
            return {"model_py": code, "log": log}

        log.append(f"[modeling_agent] {tag}syntax check failed:{compile_msg[-500:]}")
        user_prompt = f"""# Current plan.json (must be the only machine interface)
```json
{json.dumps(plan_json or {}, ensure_ascii=False, indent=2)}
```

# Current plan.md (for explanation only; do not hard-parse fields from it)
{plan_text or "(missing)"}

# The previously generated model.py failed syntax check
Error message:
```text
{compile_msg[-2000:]}
```

# Previous model.py
```python
{code}
```

Fix only syntax errors and obvious string or regular-expression mistakes. Keep the AutoWWTP-ML protocol unchanged: Train/Val/Test=8:1:1, --tune, --final-test, and the fixed 5 outer rounds executed by the controller.
Output the complete midoutput/model.py again so it passes syntax checking."""

    return {
        "model_py": code,
        "log": log,
        "fatal_error": f"model.py syntax check failed:{compile_msg[-500:]}",
        "status": "failed",
    }
