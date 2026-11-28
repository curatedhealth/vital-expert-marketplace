# 03 — Assemble

```bash
python3 tools/assemble_report.py manifest.json --out report.json --md report.md
python3 scripts/preflight_refuse_scan.py report.md
```

The report keeps every option `recommended=false` and holds no recommendation language. The deal lead confirms each proposed status.
