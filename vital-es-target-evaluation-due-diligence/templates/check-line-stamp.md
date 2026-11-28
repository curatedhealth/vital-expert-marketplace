# Check-line stamp

Every skill close emits one line for the work record.

```bash
python3 tools/stamp_check_line.py --skill <skill-id> --extra "gaps=N checks=M"
```

## Shape

```text
DD / <skill-id>: offline · UNSIGNED · <optional count summary> · Draft
```

Modes: `offline` (default), `method` (scripts ran), `assemble` (integrated report only). The stamp records what ran; it is not a sign-off and not a test result.
