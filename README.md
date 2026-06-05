# Part 1 - Data Audit, EDA & Business Understanding

This repository audits the D2C churn dataset, explores churn-risk patterns, and summarizes business implications.

## Run

```bash
pip install -r requirements.txt
python eda_audit.py
```

The notebook `eda_audit.ipynb` mirrors the script. Outputs are written to `outputs/`.

## Leakage Note

Orders after `2025-09-30` are used only to understand label construction and are excluded from feature-style EDA.
