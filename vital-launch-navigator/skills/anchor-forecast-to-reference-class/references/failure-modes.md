# Failure modes: anchor-forecast-to-reference-class

| ID | Failure | Seen as | Guard | Status |
|---|---|---|---|---|
| FM-K1 | Analogs too old for current access dynamics | analog set spans very different eras | task 04 caveat; the team records the era of each analog | [CHECK] (design guard; no external source traced) |
| FM-K2 | Selection bias toward fast-peaking launches | only successful analogs listed | analog chooser and criteria are named; task 04 caveat | [CHECK] (design guard; no external source traced) |
| FM-K3 | Cross-indication mismatch | analogs from unlike disease areas | criteria are written down and reviewed by the strategy lead | [CHECK] (design guard; no external source traced) |
| FM-K4 | Uplift treated as validated | "the correction is proven" | no uplift constant in the script; mixed-evidence and no-validation statements are required in every output | [CHECK] (design guard; no external source traced) |
| FM-K5 | Timepoints pooled | analogs measured at different horizons in one distribution | script flags mixed timepoints | [CHECK] (design guard; no external source traced) |
| FM-K6 | Analogs invented or fetched by the skill | a row with no source | script refuses an analog with no source; intake forbids | [CHECK] (design guard; no external source traced) |
| FM-K7 | Minimum n borrowed | a familiar count used | script refuses without a team-set minimum | [CHECK] (design guard; no external source traced) |
