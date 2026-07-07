# langgraph-en

AutoWWTP-ML multi-agent CLI adapted from the `codex-cn` protocol.

## Features

- Normal input: regular chat.
- Input containing `Modeling using AutoWWTP-ML`: automatically starts the LangGraph multi-agent modeling workflow.
- Multi-agent workflow: KnowledgeAgent -> PlanAgent -> ModelingAgent -> fixed 5-round Tune -> Final Test -> AnalysisAgent.
- Modeling protocol aligned with `codex-cn`: Train/Val/Test=8:1:1, fixed 5 outer rounds, final model selected only by validation R2, and the test set evaluated only once at the end.
- `PlanAgent` generates both the human-readable `midoutput/plan.md` and the machine interface `midoutput/plan.json`; later agents rely on `plan.json` to reduce Markdown parsing errors.

## Run

In PowerShell:

```powershell
cd F:\wyq\lunwen\lunwen23_AutoWWTP-ML\code\langgraph-en
$env:KIMI_API_KEY="your_key"
python run_cli.py
```

## Trigger Modeling

AutoWWTP-ML modeling starts only when the input contains this exact trigger phrase:

```text
Modeling using AutoWWTP-ML
```

Examples:

```powershell
python run_cli.py -m "Modeling using AutoWWTP-ML. Run task9"
python run_cli.py -m "Modeling using AutoWWTP-ML. Build a Linear Regression model to predict effluent chemical oxygen demand concentration, using the WWTP historical operational data located at input\ExampledData.xlsx"
```

Any input without this phrase is handled as normal chat.

Single-run examples:

```powershell
python run_cli.py -m "Modeling using AutoWWTP-ML. Run task9"
python run_cli.py -m "Hello, introduce this project"
```

## Human-in-the-loop

Human-in-the-loop confirmation is off by default. Turn it on by setting the corresponding environment variable to `1` before running the CLI:

```powershell
$env:AUTOWWTP_HITL_KNOWLEDGE="1"
$env:AUTOWWTP_HITL_PLAN="1"
$env:AUTOWWTP_HITL_REPORT="1"
python run_cli.py -m "Modeling using AutoWWTP-ML. Run task9"
```

Available switches:

- `AUTOWWTP_HITL_KNOWLEDGE=1`: pause after `WWTPDomainKnowledge.md` is generated.
- `AUTOWWTP_HITL_PLAN=1`: pause after `plan.md` and `plan.json` are generated.
- `AUTOWWTP_HITL_REPORT=1`: pause after the final report is generated.

At each enabled pause, review or edit the generated files, then enter `yes` to continue. Any other input stops the workflow.

To turn a switch off in the current PowerShell session:

```powershell
$env:AUTOWWTP_HITL_KNOWLEDGE="0"
$env:AUTOWWTP_HITL_PLAN="0"
$env:AUTOWWTP_HITL_REPORT="0"
```

## Common Environment Variables

- `KIMI_API_KEY`: used by the current default Kimi configuration.
- Other models can be switched in `config.py`, with corresponding keys such as `OPUS_API_KEY`, `GPT_API_KEY`, `GEMINI_API_KEY`, etc.
- `AUTOWWTP_PYTHON_EXEC`: Python interpreter for subprocesses; defaults to the current Python.
- `AUTOWWTP_HITL_KNOWLEDGE=1`: human confirmation after domain-knowledge generation.
- `AUTOWWTP_HITL_PLAN=1`: human confirmation after plan generation.
- `AUTOWWTP_HITL_REPORT=1`: human confirmation after report generation.

## Directories

- `input/`: input data.
- `task/`: task files copied from `codex-cn/task` and translated to English.
- `midoutput/`: intermediate artifacts.
- `output/`: models, figures, and reports.
