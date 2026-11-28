# /val-adapt-te

Map Target Evaluation & Due Diligence 0.3.0 registers into Financial Modeling & Valuation script inputs.

## When to use
Before build-dcf-model, calculate-risk-adjusted-npv, validate-valuation-assumptions, or design-valuation-scenarios when the upstream facts are TE 0.3.0 outputs (revenue, timeline/PoS, exclusivity, financial, commercial option set).

## How
1. Collect paths to the five TE registers (signed for adopted runs; preview mode allowed for gap inventory only).
2. Optionally collect `stage_costs`, a dated FX table with source (only if combining currencies), and `valuation_date`.
3. Run:

```bash
python3 tools/adapt_te_registers.py manifest.json --out adapted.json --pretty
```

4. Feed `adapted.json` blocks into the valuation skill scripts. Do not rebuild TE figures in those skills.
5. Hard refuses: UNSIGNED as adopted (E_UNSIGNED), mixed currencies without FX (E_FX_MIXED), FX table without date/source (E_FX_TABLE), applied PoS on revenue (E_APPLIED_POS).

Owner rules A1–A4 and ENGINEERING RULE FV-DATE-TO-YEAR are stated in the adapter docstring. [GAP] and [CHECK] are never filled.
