"""
AutoWWTP-ML report-generation template.

This script is a code framework. The analysis agent fills the AGENT_FILL_* text
blocks, writes the completed script to midoutput/generate_report.py, and runs it.

Required inputs:
  - midoutput/plan.md
  - midoutput/metrics.json
  - midoutput/data_info.json
  - output/figures/fig1_predicted_vs_actual.png
  - output/figures/fig2_residual_distribution.png
  - output/figures/fig3_train_val_test_r2.png
  - output/figures/fig4_shap_bar.png
  - output/figures/fig5_shap_beeswarm.png

Outputs:
  - output/report.md
  - output/report.pdf
"""

import json
import re
from datetime import datetime
from pathlib import Path

from markdown_pdf import MarkdownPdf, Section

BASE_DIR = Path(__file__).resolve().parent.parent
MID_DIR = BASE_DIR / "midoutput"
OUT_DIR = BASE_DIR / "output"
FIG_DIR = OUT_DIR / "figures"


def read_text(path: Path, default: str = "") -> str:
    return path.read_text(encoding="utf-8") if path.exists() else default


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def extract_target_var(plan_text: str, plan_json: dict) -> str:
    if plan_json.get("target_col"):
        return str(plan_json["target_col"])
    m = re.search(r"Target variables:\s*\d+\s*variables:\s*\[([^\]]+)\]", plan_text)
    return m.group(1).split(",")[0].strip() if m else "EFF-COD"


def extract_model_name(plan_json: dict) -> str:
    return str(plan_json.get("model_type") or "AutoWWTP-ML model")


def extract_feature_list(data_info: dict, plan_json: dict) -> list:
    features = data_info.get("feature_cols") or plan_json.get("feature_cols") or []
    return [str(x) for x in features]


def fmt_metric(metrics: dict, stage: str, key: str) -> str:
    value = metrics.get(stage, {}).get(key)
    if isinstance(value, (int, float)):
        return f"{value:.4f}"
    return "N/A"


def shape_n(data_info: dict, key: str) -> str:
    value = data_info.get(key, [])
    if isinstance(value, list) and value:
        return str(value[0])
    return "?"


AGENT_FILL_OVERVIEW = """[AGENT_FILL: task overview. Explain the project background, target-variable process meaning, dataset scale, original feature dimension, task type, and data-splitting method.]"""
AGENT_FILL_DATA_SOURCE = """[AGENT_FILL: data source and scale. Explain the data source, time resolution, Train/Val/Test sample counts, and feature dimension.]"""
AGENT_FILL_PREPROCESS = """[AGENT_FILL: preprocessing and feature engineering. Explain missing-value handling, outlier handling, duplicate handling, engineered features, formulas, and physical meaning.]"""
AGENT_FILL_MODEL_REASON = """[AGENT_FILL: model-selection rationale. Explain the selected model's advantages and suitability for WWTP modeling.]"""
AGENT_FILL_METRICS_INTERPRET = """[AGENT_FILL: metric interpretation. Interpret R2, RMSE/MAE, and MAPE by Train/Val/Test and discuss overfitting risk.]"""
AGENT_FILL_FIG1_ANALYSIS = """[AGENT_FILL: Figure 1 predicted-vs-actual analysis. Describe point distribution, diagonal concentration, high-value bias, and fitted trend.]"""
AGENT_FILL_FIG2_ANALYSIS = """[AGENT_FILL: Figure 2 residual analysis. Describe residual shape, centering, tails, and systematic bias.]"""
AGENT_FILL_FIG3_ANALYSIS = """[AGENT_FILL: Figure 3 Train/Val/Test R2 analysis. Compare the three R2 values and diagnose overfitting or underfitting.]"""
AGENT_FILL_FIG4_ANALYSIS = """[AGENT_FILL: Figure 4 SHAP bar analysis. List top features and compare them with domain knowledge.]"""
AGENT_FILL_FIG5_ANALYSIS = """[AGENT_FILL: Figure 5 SHAP beeswarm analysis. Explain positive and negative feature-impact directions and process consistency.]"""
AGENT_FILL_CONCLUSION_USABILITY = """[AGENT_FILL: model-usability assessment. Give an overall usability judgment and list model limitations.]"""
AGENT_FILL_CONCLUSION_SUGGESTIONS = """[AGENT_FILL: process-optimization suggestions. Provide 3-5 actionable operating recommendations based on feature importance.]"""
AGENT_FILL_CONCLUSION_FUTURE = """[AGENT_FILL: future improvements. Suggest improvements in model structure, feature expansion, data enrichment, and deployment validation.]"""


def build_report_md(plan_text: str, plan_json: dict, metrics: dict, data_info: dict, report_date: str) -> str:
    target_var = extract_target_var(plan_text, plan_json)
    model_name = extract_model_name(plan_json)
    feature_list = extract_feature_list(data_info, plan_json)
    feature_bullets = "\n".join(f"- {feat}" for feat in feature_list) if feature_list else "- No engineered or model features were identified."
    train_n = shape_n(data_info, "train_shape")
    val_n = shape_n(data_info, "val_shape")
    test_n = shape_n(data_info, "test_shape")

    def esc(s: str) -> str:
        return s.replace("{", "{{").replace("}", "}}")

    template = """---
title: "Comprehensive Analysis Report for the WWTP Effluent {target_var} Prediction Model"
author: "Automatically generated by AutoWWTP-ML"
date: "{report_date}"
---

# Comprehensive Analysis Report for the WWTP Effluent {target_var} Prediction Model

## Step 1: Task Overview and Data Loading

{fill_overview}

### Data Source and Scale

{fill_data_source}

## Step 2: Data Preprocessing

{fill_preprocess}

## Step 3: Feature Engineering

Process-meaningful features used by the model include:
{feature_bullets}

## Step 4: Data Split and Experimental Design

The workflow uses Train:Val:Test = 8:1:1. The current split contains {train_n} training records, {val_n} validation records, and {test_n} test records. Candidate models are trained on Train, selected by Val, and evaluated on Test only once after the final model is fixed.

## Step 5: Model Selection and Rationale

The selected baseline model is {model_name}.

{fill_model_reason}

## Step 6: Model Training and Tuning

The LangGraph controller executes a fixed 5-round outer tuning loop. Each `--tune` run tests at most five candidate hyperparameter combinations and selects the round winner using validation R2. After all rounds, the best historical validation R2 model is restored before final testing.

## Step 7: Evaluation Metrics and Result Analysis

| Stage | R2 | RMSE | MAE | MAPE (%) |
|------|-----|------|-----|----------|
| Train | {train_r2} | {train_rmse} | {train_mae} | {train_mape} |
| Validation | {val_r2} | {val_rmse} | {val_mae} | {val_mape} |
| Test | {test_r2} | {test_rmse} | {test_mae} | {test_mape} |

{fill_metrics_interpret}

## Step 8: Figure Display

### 8.1 Embedded Figures

#### Figure 1: Predicted vs Actual Scatter Plot

![Figure 1 Predicted vs Actual](figures/fig1_predicted_vs_actual.png)

#### Figure 2: Residual Distribution

![Figure 2 Residual Distribution](figures/fig2_residual_distribution.png)

#### Figure 3: Train/Validation/Test R2 Bar Chart

![Figure 3 Train Validation Test R2](figures/fig3_train_val_test_r2.png)

#### Figure 4: SHAP Bar Plot (Global Feature Importance)

![Figure 4 SHAP Bar](figures/fig4_shap_bar.png)

#### Figure 5: SHAP Beeswarm Plot (Feature Impact Distribution)

![Figure 5 SHAP Beeswarm](figures/fig5_shap_beeswarm.png)

### 8.2 Brief Analysis

**Figure 1 (Predicted vs Actual)**: {fill_fig1}

**Figure 2 (Residual Distribution)**: {fill_fig2}

**Figure 3 (Train/Validation/Test R2)**: {fill_fig3}

**Figure 4 (SHAP Bar)**: {fill_fig4}

**Figure 5 (SHAP Beeswarm)**: {fill_fig5}

## Step 9: Conclusions and Recommendations

### 9.1 Model Usability Assessment

{fill_usability}

### 9.2 Process Optimization Suggestions

{fill_suggestions}

### 9.3 Future Improvements

{fill_future}

---

*Report generation date: {report_date}*
"""
    return template.format(
        target_var=target_var,
        report_date=report_date,
        model_name=model_name,
        feature_bullets=feature_bullets,
        train_n=train_n,
        val_n=val_n,
        test_n=test_n,
        train_r2=fmt_metric(metrics, "train", "R2"),
        train_rmse=fmt_metric(metrics, "train", "RMSE"),
        train_mae=fmt_metric(metrics, "train", "MAE"),
        train_mape=fmt_metric(metrics, "train", "MAPE"),
        val_r2=fmt_metric(metrics, "val", "R2"),
        val_rmse=fmt_metric(metrics, "val", "RMSE"),
        val_mae=fmt_metric(metrics, "val", "MAE"),
        val_mape=fmt_metric(metrics, "val", "MAPE"),
        test_r2=fmt_metric(metrics, "test", "R2"),
        test_rmse=fmt_metric(metrics, "test", "RMSE"),
        test_mae=fmt_metric(metrics, "test", "MAE"),
        test_mape=fmt_metric(metrics, "test", "MAPE"),
        fill_overview=esc(AGENT_FILL_OVERVIEW),
        fill_data_source=esc(AGENT_FILL_DATA_SOURCE),
        fill_preprocess=esc(AGENT_FILL_PREPROCESS),
        fill_model_reason=esc(AGENT_FILL_MODEL_REASON),
        fill_metrics_interpret=esc(AGENT_FILL_METRICS_INTERPRET),
        fill_fig1=esc(AGENT_FILL_FIG1_ANALYSIS),
        fill_fig2=esc(AGENT_FILL_FIG2_ANALYSIS),
        fill_fig3=esc(AGENT_FILL_FIG3_ANALYSIS),
        fill_fig4=esc(AGENT_FILL_FIG4_ANALYSIS),
        fill_fig5=esc(AGENT_FILL_FIG5_ANALYSIS),
        fill_usability=esc(AGENT_FILL_CONCLUSION_USABILITY),
        fill_suggestions=esc(AGENT_FILL_CONCLUSION_SUGGESTIONS),
        fill_future=esc(AGENT_FILL_CONCLUSION_FUTURE),
    )


def md_to_pdf(md_path: Path, pdf_path: Path) -> bool:
    """Convert Markdown to PDF with markdown_pdf and embed relative figures."""
    try:
        pdf = MarkdownPdf()
        root_dir = str(OUT_DIR.absolute())
        md_text = md_path.read_text(encoding="utf-8")
        pdf.add_section(Section(md_text, toc=False, root=root_dir))
        pdf.save(str(pdf_path))
        print(f"[OK] PDF generated with markdown_pdf / PyMuPDF: {pdf_path}")
        return True
    except Exception as exc:
        print(f"[ERROR] PDF generation failed: {exc}")
        return False


def main() -> int:
    print("=" * 60)
    print("AutoWWTP-ML report-generation script")
    print("=" * 60)

    plan_text = read_text(MID_DIR / "plan.md")
    plan_json = read_json(MID_DIR / "plan.json")
    metrics = read_json(MID_DIR / "metrics.json")
    data_info = read_json(MID_DIR / "data_info.json")
    report_date = datetime.now().strftime("%Y/%m/%d")

    md_content = build_report_md(plan_text, plan_json, metrics, data_info, report_date)
    md_path = OUT_DIR / "report.md"
    md_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text(md_content, encoding="utf-8")
    print(f"[OK] Markdown report written to: {md_path}")

    pdf_path = OUT_DIR / "report.pdf"
    success = md_to_pdf(md_path, pdf_path)
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
