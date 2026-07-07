"""OrchestrationAgent: LangGraph main orchestration graph。

Main control flow corresponding to codex-cn:
prepare -> knowledge -> plan -> modeling -> outer_tune_loop -> final_test -> analysis -> summary
"""
from __future__ import annotations

import json
import math
import shutil

from langgraph.graph import END, START, StateGraph

import config
from agents import analysis_agent, knowledge_agent, modeling_agent, plan_agent
from state import AgentState
from utils import run_python


def prepare_environment(state: AgentState) -> dict:
    config.ensure_dirs()
    cleanup_globs = [
        (config.MID_DIR, "*.md"),
        (config.MID_DIR, "*.xlsx"),
        (config.MID_DIR, "*.json"),
        (config.MID_DIR, "*.npy"),
        (config.MID_DIR, "*.py"),
        (config.FIG_DIR, "*.png"),
        (config.MODEL_DIR, "*.pkl"),
    ]
    removed = 0
    for folder, pattern in cleanup_globs:
        for f in folder.glob(pattern):
            try:
                f.unlink()
                removed += 1
            except OSError:
                pass

    log = list(state.get("log", []))
    log.append(f"[prepare] Cleared historical intermediate artifacts: {removed} files")
    return {"log": log, "status": "running"}


def _maybe_confirm(stage: str, path_text: str, enabled: bool) -> None:
    if not enabled:
        return
    print("\n" + "=" * 60)
    print(f"[HITL] {stage} generated:{path_text}")
    print("Please review or edit it, then enter yes to continue; any other input stops the workflow.")
    print("=" * 60)
    ans = input("> ").strip().lower()
    if ans not in {"y", "yes"}:
        raise RuntimeError(f"User did not confirm {stage}")


def confirm_knowledge(state: AgentState) -> dict:
    _maybe_confirm("domain knowledge", str(config.KNOWLEDGE_PATH), config.HITL_AFTER_KNOWLEDGE)
    log = list(state.get("log", []))
    log.append("[confirm_knowledge] completed")
    return {"log": log}


def confirm_plan(state: AgentState) -> dict:
    _maybe_confirm("modeling plan", str(config.PLAN_PATH), config.HITL_AFTER_PLAN)
    log = list(state.get("log", []))
    required = ["input_file", "target_col", "feature_cols", "model_type", "split_ratio", "param_grid"]
    plan_json = state.get("plan_json")
    if not plan_json and config.PLAN_JSON_PATH.exists():
        try:
            plan_json = json.loads(config.PLAN_JSON_PATH.read_text(encoding="utf-8"))
        except Exception as e:
            return {"log": log, "fatal_error": f"plan.json parse failed:{e}", "status": "failed"}
    missing = [key for key in required if not plan_json or key not in plan_json]
    if missing:
        return {"log": log, "fatal_error": f"plan.json is missing required fields:{missing}", "status": "failed"}
    if not plan_json.get("feature_cols"):
        return {"log": log, "fatal_error": "plan.json feature_cols is empty", "status": "failed"}
    log.append("[confirm_plan] completed; plan.json machine interface validation passed")
    return {"log": log, "plan_json": plan_json}


def _read_val_r2() -> float:
    if not config.METRICS_PATH.exists():
        return float("nan")
    try:
        metrics = json.loads(config.METRICS_PATH.read_text(encoding="utf-8"))
    except Exception:
        return float("nan")
    val = metrics.get("val", {})
    if isinstance(val, dict):
        for key in ["R2", "r2", "val_R2", "val_r2"]:
            if key in val:
                return float(val[key])
    for key in ["val_R2", "val_r2"]:
        if key in metrics:
            return float(metrics[key])
    return float("nan")


def _copy_current_to_best() -> None:
    model = config.MODEL_DIR / "model.pkl"
    best_model = config.MODEL_DIR / "best_model.pkl"
    if model.exists():
        shutil.copy2(model, best_model)
    scaler = config.MODEL_DIR / "scaler.pkl"
    best_scaler = config.MODEL_DIR / "best_scaler.pkl"
    if scaler.exists():
        shutil.copy2(scaler, best_scaler)


def _restore_best_to_current() -> None:
    best_model = config.MODEL_DIR / "best_model.pkl"
    model = config.MODEL_DIR / "model.pkl"
    if best_model.exists():
        shutil.copy2(best_model, model)
    best_scaler = config.MODEL_DIR / "best_scaler.pkl"
    scaler = config.MODEL_DIR / "scaler.pkl"
    if best_scaler.exists():
        shutil.copy2(best_scaler, scaler)


def outer_tune_loop(state: AgentState) -> dict:
    """Run fixed --tune rounds and select the global best model using val.R2 only."""
    log = list(state.get("log", []))
    results: list[dict] = []
    best_val = float("-inf")
    had_valid = False

    for round_no in range(1, config.OUTER_TUNE_ROUNDS + 1):
        log.append(f"[outer] Round {round_no}/{config.OUTER_TUNE_ROUNDS} tune started")
        rc, out, err = run_python(config.MODEL_PY_PATH, args=["--tune"], cwd=config.BASE_DIR, timeout=1800)
        val_r2 = _read_val_r2() if rc == 0 else float("nan")
        item = {
            "round": round_no,
            "returncode": rc,
            "val_R2": None if math.isnan(val_r2) else val_r2,
        }
        results.append(item)
        log.append(f"[outer] Round {round_no} ended rc={rc}, val_R2={item['val_R2']}")

        if rc == 0 and not math.isnan(val_r2):
            had_valid = True
            if val_r2 > best_val:
                best_val = val_r2
                _copy_current_to_best()
                log.append(f"[outer] Updated best_model, best val R2={best_val:.6f}")
        else:
            log.append(f"[outer] Round {round_no} had no valid candidate, stderr tail:{err[-500:]}")
            if rc != 0:
                return {
                    "log": log,
                    "outer_results": results,
                    "best_val_R2": float("nan"),
                    "fatal_error": (
                        f"model.py --tune Round {round_no} failed; later outer repetitions have been stopped."
                        f"Error tail:{err[-500:]}"
                    ),
                    "status": "failed",
                }

    if not had_valid:
        return {
            "log": log,
            "outer_results": results,
            "best_val_R2": float("nan"),
            "fatal_error": "No valid metrics.json or val.R2 was obtained in the 5 tune rounds",
            "status": "failed",
        }

    _restore_best_to_current()
    log.append(f"[outer] Fixed 5 rounds completed; restored the best_model with historical best val R2={best_val:.6f}")
    return {"log": log, "outer_results": results, "best_val_R2": best_val}


def final_test(state: AgentState) -> dict:
    log = list(state.get("log", []))
    if state.get("fatal_error"):
        return {"log": log}
    rc, out, err = run_python(config.MODEL_PY_PATH, args=["--final-test"], cwd=config.BASE_DIR, timeout=1800)
    log.append(f"[final-test] completed rc={rc}")
    if rc != 0:
        return {
            "log": log,
            "last_returncode": rc,
            "last_stdout": out,
            "last_stderr": err,
            "fatal_error": f"--final-test execution failed:{err[-500:]}",
            "status": "failed",
        }
    metrics = {}
    if config.METRICS_PATH.exists():
        try:
            metrics = json.loads(config.METRICS_PATH.read_text(encoding="utf-8"))
        except Exception as e:
            log.append(f"[final-test] metrics.json parse failed:{e}")
    return {"log": log, "last_returncode": rc, "final_metrics": metrics}


def confirm_report(state: AgentState) -> dict:
    _maybe_confirm("final report", f"{config.REPORT_MD_PATH}, {config.REPORT_PDF_PATH}", config.HITL_AFTER_REPORT)
    log = list(state.get("log", []))
    log.append("[confirm_report] completed")
    return {"log": log}


def report_summary(state: AgentState) -> dict:
    log = list(state.get("log", []))
    log.append("[summary] Artifact list:")
    artifacts = [
        config.KNOWLEDGE_PATH,
        config.PLAN_PATH,
        config.PLAN_JSON_PATH,
        config.MODEL_PY_PATH,
        config.MID_DIR / "TrainData.xlsx",
        config.MID_DIR / "ValData.xlsx",
        config.MID_DIR / "TestData.xlsx",
        config.TUNING_RESULTS_PATH,
        config.METRICS_PATH,
        config.MODEL_DIR / "model.pkl",
        config.MODEL_DIR / "best_model.pkl",
        config.MID_DIR / "True.xlsx",
        config.MID_DIR / "Predict.xlsx",
        config.FIG_DIR / "fig1_predicted_vs_actual.png",
        config.FIG_DIR / "fig2_residual_distribution.png",
        config.FIG_DIR / "fig3_train_val_test_r2.png",
        config.FIG_DIR / "fig4_shap_bar.png",
        config.FIG_DIR / "fig5_shap_beeswarm.png",
        config.REPORT_MD_PATH,
        config.REPORT_PDF_PATH,
    ]
    for path in artifacts:
        try:
            rel = path.relative_to(config.BASE_DIR)
        except ValueError:
            rel = path
        log.append(f"  {'[OK]' if path.exists() else '[--]'} {rel}")
    status = "failed" if state.get("fatal_error") else "ok"
    return {"log": log, "status": status}


def route_after_outer(state: AgentState) -> str:
    return "report_summary" if state.get("fatal_error") else "final_test"


def route_after_modeling(state: AgentState) -> str:
    return "report_summary" if state.get("fatal_error") else "outer_tune_loop"


def route_after_plan(state: AgentState) -> str:
    return "report_summary" if state.get("fatal_error") else "modeling_agent"


def route_after_final(state: AgentState) -> str:
    return "report_summary" if state.get("fatal_error") else "analysis_agent"


def build_graph():
    g = StateGraph(AgentState)
    g.add_node("prepare_environment", prepare_environment)
    g.add_node("knowledge_agent", knowledge_agent)
    g.add_node("confirm_knowledge", confirm_knowledge)
    g.add_node("plan_agent", plan_agent)
    g.add_node("confirm_plan", confirm_plan)
    g.add_node("modeling_agent", modeling_agent)
    g.add_node("outer_tune_loop", outer_tune_loop)
    g.add_node("final_test", final_test)
    g.add_node("analysis_agent", analysis_agent)
    g.add_node("confirm_report", confirm_report)
    g.add_node("report_summary", report_summary)

    g.add_edge(START, "prepare_environment")
    g.add_edge("prepare_environment", "knowledge_agent")
    g.add_edge("knowledge_agent", "confirm_knowledge")
    g.add_edge("confirm_knowledge", "plan_agent")
    g.add_edge("plan_agent", "confirm_plan")
    g.add_conditional_edges("confirm_plan", route_after_plan, {
        "modeling_agent": "modeling_agent",
        "report_summary": "report_summary",
    })
    g.add_conditional_edges("modeling_agent", route_after_modeling, {
        "outer_tune_loop": "outer_tune_loop",
        "report_summary": "report_summary",
    })
    g.add_conditional_edges("outer_tune_loop", route_after_outer, {
        "final_test": "final_test",
        "report_summary": "report_summary",
    })
    g.add_conditional_edges("final_test", route_after_final, {
        "analysis_agent": "analysis_agent",
        "report_summary": "report_summary",
    })
    g.add_edge("analysis_agent", "confirm_report")
    g.add_edge("confirm_report", "report_summary")
    g.add_edge("report_summary", END)
    return g.compile()
