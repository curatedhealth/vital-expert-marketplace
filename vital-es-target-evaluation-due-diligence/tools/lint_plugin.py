#!/usr/bin/env python3
"""Lint this plugin against the plugin anatomy v1.2 (sections 1, 3, 7, 8 and 11) and the skill authoring standard v0.1.

Usage: lint_plugin.py [plugin folder] [--leakage-file FILE]
  --leakage-file  a text file (kept OUTSIDE the plugin) with one forbidden name per line; matches are errors.
Exit 0 = no finding, 1 = findings, 2 = setup error. Needs PyYAML. Read-only: it writes nothing.

Plugin level: plugin.json required fields and allowed values (section 11); no unknown proof-claim keys; release_state
agrees across plugin.json, the README and every skill; every skill metadata.version equals the plugin version; README
fixed headings checked as markdown headings; references/why-this-agent.md; agent frontmatter (owns every job skill,
executors present); command frontmatter shape; the Stop hook command; hygiene (no __pycache__ or .pyc, no absolute local paths
(/Users/, /home/, /root/, /tmp/, Windows drive), no pointer to records kept outside the plugin).
Reference tables: the Status column begins with VERIFIED, CORRECTED, PARTIAL, UNVERIFIED, [CHECK] or [GAP] as a whole
token (section 3.7, R11); grounding registers also allow ENGINEERING RULE. Tables without a Status column are skipped.
Stub files (section 8) are listed separately and are never findings.
"""
import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("PyYAML is required", file=sys.stderr)
    sys.exit(2)

FM = re.compile(r"\A---\n(.*?)\n---\n", re.S)
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FULL_META = ["level", "register_code", "verb", "capability", "mission", "agent", "atoms", "requires", "release_state"]
FULL_FILES = ["SKILL.md", "intake.md", "governance.md", "references/method-standards.md", "references/failure-modes.md", "evals/evals.json"]
FULL_DIRS = ["tasks", "scripts", "templates", "examples", "evals/fixtures"]
STUBS = []
MAP = "target-evaluation-due-diligence-capability-map"
FULL = ["review-clinical-data-quality", "estimate-development-risk-and-timeline",
        "assess-ip-portfolio-and-freedom-to-operate", "evaluate-regulatory-pathway-and-legal-risk",
        "analyze-financial-statements-and-tax", "assess-scientific-validity-and-moa",
        "evaluate-market-opportunity-and-competitive-position", "forecast-revenue-and-price-ranges", "determine-commercial-viability"]
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
CHAIN = list(FULL)
CARD_FIELDS = ["Input", "Atom", "Tool", "Template", "Output", "Check", "Human"]
VP = re.compile(r"VP-[A-Z]-\d{3}")
REG_KEYS = ["id", "source_id", "section", "page", "text", "url", "access_date", "cue"]

# anatomy v1.2 section 11 (machine-read rules)
PLUGIN_REQUIRED = ["name", "version", "release_state", "description", "tier", "capability_code", "domain", "depends_on", "generated_by"]
RELEASE_STATES = ["Draft", "Pilot", "Back-tested", "Released"]
TIERS = ["Full", "Standard", "Light"]
PLUGIN_KNOWN = set(PLUGIN_REQUIRED) | {"author", "license", "skills", "keywords", "userConfig", "homepage", "repository"}
PLUGIN_BANNED = {"tier_proof_status"}
README_ALL = ["Status", "Depends on", "Not covered", "Tier", "[CHECK] means"]
README_ANY = [["Back-test", "Known-answer"]]
WHY_THIS_AGENT = "references/why-this-agent.md"
REGISTER_FIELDS = ["failure_mode_screen", "gaps", "reviewer"]
COMMAND_KEYS = ["command", "args", "intake", "mission"]

# anatomy v1.2 section 3.7 (R11): status vocabulary, whole token
STATUS_WORDS = ["VERIFIED", "CORRECTED", "PARTIAL", "UNVERIFIED", "[CHECK]", "[GAP]"]
GROUNDING_EXTRA = ["ENGINEERING RULE"]
_TOKEN_END = r"(?=$|[\s(,;:.*`]|\s[-\u2014\u2013])"

# hygiene: pointers to records kept outside the plugin, and absolute local paths
OUTSIDE_POINTERS = [
    (re.compile(r"(?<![\w-])diligence/"), "pointer to the internal diligence/ folder"),
    (re.compile(r"docs/due_diligence"), "pointer to local docs/due_diligence"),
    (re.compile(r"evals/known-answer/runs/"), "pointer to run transcripts kept outside the plugin"),
    (re.compile(r"\bGRADE_SHEET\b"), "pointer to GRADE_SHEET (kept outside the plugin)"),
    (re.compile(r"\bBUILD_LOG\b"), "pointer to BUILD_LOG (kept outside the plugin)"),
    (re.compile(r"\bEXAMPLES_REAL_PRECEDENTS\b"), "pointer to EXAMPLES_REAL_PRECEDENTS (kept outside the plugin)"),
    (re.compile(r"smoke-archive"), "pointer to the smoke archive (kept outside the plugin)"),
]
ABS_PATHS = [(re.compile(r"/Users/[A-Za-z0-9._-]+"), "absolute local path /Users/"),
             (re.compile(r"(?<![\w.:/-])/(?:home|root|tmp)/[A-Za-z0-9._-]+"), "absolute local path /home/, /root/ or /tmp/"),
             (re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/](?:Users|home|tmp|Windows|Documents and Settings|[A-Za-z0-9._ -]+[\\/])"),
              "absolute local path (Windows drive)")]
TEXT_SUFFIXES = {".md", ".json", ".py", ".txt", ".yaml", ".yml", ".sh", ".sha256", ".jsonl", ".csv"}
SELF_EXEMPT = {"tools/lint_plugin.py", "tools/test_lint_plugin.py"}


def status_ok(cell, extra=()):
    """True when a Status cell begins with an allowed status as a whole token."""
    c = cell.strip().lstrip("*`_ ").strip()
    for w in list(STATUS_WORDS) + list(extra):
        if re.match(re.escape(w) + _TOKEN_END, c):
            return True
    return False


def status_word(cell, extra=()):
    c = cell.strip().lstrip("*`_ ").strip()
    for w in list(STATUS_WORDS) + list(extra):
        if re.match(re.escape(w) + _TOKEN_END, c):
            return w
    return None


def split_row(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def tables(text):
    """Yield (header cells, list of data rows) for every markdown table in a text."""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if lines[i].startswith("|") and i + 1 < len(lines) and re.match(r"^\|\s*:?-{3,}", lines[i + 1]):
            header = split_row(lines[i])
            rows = []
            j = i + 2
            while j < len(lines) and lines[j].startswith("|"):
                rows.append(split_row(lines[j]))
                j += 1
            yield header, rows
            i = j
        else:
            i += 1


def status_column_findings(path, label, extra=()):
    """Findings for every table in a file whose header has a Status column."""
    out = []
    for header, rows in tables(path.read_text(errors="ignore")):
        idx = [k for k, h in enumerate(header) if h.strip("* ").lower() == "status"]
        if not idx:
            continue
        k = idx[0]
        for r in rows:
            if len(r) <= k:
                continue
            if not status_ok(r[k], extra):
                out.append(f"{label}: Status '{r[k][:40]}' is not one of {', '.join(STATUS_WORDS + list(extra))} (row: {' | '.join(r)[:60]})")
    return out


def table_rows(path):
    """Yield the cells of every data row of every markdown table in a file."""
    for line in path.read_text().splitlines():
        if line.startswith("|") and not line.startswith("|---"):
            yield [c.strip() for c in line.strip().strip("|").split("|")]


def all_chain_ids(root):
    out = set()
    for name in CHAIN:
        f = root / "skills" / name / "references/verbatim-passages.json"
        if f.is_file():
            try:
                out |= {p["id"] for p in json.loads(f.read_text())["passages"]}
            except Exception:
                pass
    return out


def chain_checks(sk, fm, e):
    n = sk.name
    union = all_chain_ids(sk.parent.parent)
    meta = fm.get("metadata") or {}
    for k in ("tier", "feeds", "tools"):
        if not meta.get(k):
            e(f"{n}: metadata.{k} missing (anatomy 1.1, 3.1)")
    for card in sorted((sk / "tasks").glob("0*.md")):
        txt = card.read_text()
        for f in CARD_FIELDS:
            if not re.search(rf"^{f}:\s*\S", txt, re.M):
                e(f"{n}/tasks/{card.name}: field '{f}' missing or empty")
    reg = sk / "references/verbatim-passages.json"
    ids = set()
    if not reg.is_file():
        e(f"{n}: references/verbatim-passages.json missing")
    else:
        try:
            passages = json.loads(reg.read_text())["passages"]
        except Exception as ex:
            passages = []
            e(f"{n}: verbatim register does not parse: {ex}")
        for p in passages:
            for k in REG_KEYS:
                if k == "page":
                    if "page" not in p:
                        e(f"{n}: passage {p.get('id')} lacks the page key")
                elif not p.get(k):
                    e(f"{n}: passage {p.get('id')} lacks {k}")
            if p.get("id") in ids:
                e(f"{n}: duplicate passage id {p.get('id')}")
            ids.add(p.get("id"))
    for f in sk.rglob("*"):
        if f.is_file() and f.suffix in {".md", ".json", ".py"} and f.name != "verbatim-passages.json" and "__pycache__" not in f.parts:
            for pid in sorted(set(VP.findall(f.read_text(errors="ignore")))):
                if pid not in union:
                    e(f"{n}/{f.relative_to(sk)}: pointer {pid} not in any chain register")
    gov = sk / "governance.md"
    in_gates = False
    for line in gov.read_text().splitlines():
        if line.startswith("## Human gates"):
            in_gates = True
        elif line.startswith("## "):
            in_gates = False
        elif in_gates and line.startswith("|") and not line.startswith("|---") and not line.startswith("| Gate"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 3 or not cells[-1]:
                e(f"{n}/governance.md: gate without a deciding role: {line[:60]}")
    # grounding register: statuses (six + ENGINEERING RULE), no UNGROUNDED, VERIFIED rows resolve
    gr = sk / "references/grounding-register.md"
    if not gr.is_file():
        e(f"{n}: references/grounding-register.md missing")
    else:
        rows = [r for r in table_rows(gr) if r and r[0] != "Item type"]
        if not rows:
            e(f"{n}: grounding register is empty")
        types = {r[0] for r in rows}
        for need in ("step", "task card", "template", "constant or list", "detection question", "example", "eval fixture"):
            if need not in types:
                e(f"{n}: grounding register has no '{need}' row")
        for r in rows:
            if len(r) < 4:
                e(f"{n}: grounding row malformed: {r[:2]}")
                continue
            w = status_word(r[2], GROUNDING_EXTRA)
            if w is None:
                e(f"{n}: grounding row '{r[1]}' has status '{r[2]}'")
            elif w == "VERIFIED" and not (set(VP.findall(r[3])) and set(VP.findall(r[3])) <= union):
                e(f"{n}: grounding row '{r[1]}' is VERIFIED without a resolving passage id")
            elif w == "ENGINEERING RULE" and len(r[3]) < 15:
                e(f"{n}: grounding row '{r[1]}' is ENGINEERING RULE without a reason")
    # method standards and failure modes: VERIFIED rows carry a resolving passage id
    for refname in ("method-standards.md", "failure-modes.md"):
        p = sk / "references" / refname
        if not p.is_file():
            continue
        for header, rows in tables(p.read_text()):
            idx = [k for k, h in enumerate(header) if h.strip("* ").lower() == "status"]
            if not idx:
                continue
            for r in rows:
                if len(r) <= idx[0]:
                    continue
                line = " | ".join(r)
                if status_word(r[idx[0]]) == "VERIFIED":
                    found = set(VP.findall(line))
                    if not found or not found <= union:
                        e(f"{n}/references/{refname}: VERIFIED row without a resolving passage id: {line[:60]}")
                    if "summary-level" in line.lower():
                        e(f"{n}/references/{refname}: summary-level reading marked VERIFIED (use PARTIAL): {line[:60]}")


def frontmatter(path):
    m = FM.match(path.read_text())
    if not m:
        return None
    return yaml.safe_load(m.group(1))


def headings(text):
    """Markdown heading texts (any level), without the leading #s."""
    return [m.group(2).strip() for m in re.finditer(r"^(#{1,6})\s+(.+?)\s*#*\s*$", text, re.M)]


def readme_findings(readme):
    out = []
    hs = headings(readme)
    for need in README_ALL:
        if not any(h.startswith(need) for h in hs):
            out.append(f"README lacks the heading '{need}'")
    for group in README_ANY:
        if not any(h.startswith(g) for h in hs for g in group):
            out.append(f"README lacks a heading starting with one of {group}")
    return out


def release_state_of_readme(readme):
    """First word of the release state in the README status block, lower case, or None."""
    m = re.search(r"^\s*(?:\*\*)?(?:Release state|Status)(?:\*\*)?\s*:\s*(?:\*\*)?\s*([A-Za-z-]+)", readme, re.M)
    return m.group(1).lower() if m else None


def plugin_json_findings(pj, root_name=None):
    out = []
    for k in PLUGIN_REQUIRED:
        if k not in pj or pj.get(k) in (None, "", []):
            out.append(f"plugin.json: required field '{k}' missing or empty")
    if pj.get("release_state") and pj["release_state"] not in RELEASE_STATES:
        out.append(f"plugin.json: release_state '{pj['release_state']}' not in {RELEASE_STATES}")
    if pj.get("tier") and pj["tier"] not in TIERS:
        out.append(f"plugin.json: tier '{pj['tier']}' not in {TIERS}")
    if "vital-core-atoms" not in (pj.get("depends_on") or []):
        out.append("plugin.json: depends_on must include vital-core-atoms")
    v = str(pj.get("version", ""))
    if v and not re.match(r"^\d+\.\d+\.\d+$", v):
        out.append(f"plugin.json: version '{v}' is not plain MAJOR.MINOR.PATCH")
    name = pj.get("name", "")
    if name and not NAME_RE.match(name):
        out.append("plugin.json: name must be lowercase-hyphen")
    if root_name and root_name.startswith("vital-") and name != root_name:
        out.append(f"plugin.json: name '{name}' does not equal the folder name '{root_name}'")
    for k in sorted(PLUGIN_BANNED & set(pj)):
        out.append(f"plugin.json: key '{k}' carries a proof claim; remove it")
    return out


def plugin_json_unknown_keys(pj):
    return sorted(set(pj) - PLUGIN_KNOWN - PLUGIN_BANNED)


def agent_findings(root):
    out = []
    agents = sorted((root / "agents").glob("*.md"))
    if not agents:
        return ["agents/: no agent file"]
    for a in agents:
        fm = frontmatter(a)
        if not isinstance(fm, dict):
            out.append(f"agents/{a.name}: frontmatter does not parse")
            continue
        for k in ("name", "level", "capability", "owns_competencies", "human_gates"):
            if not fm.get(k):
                out.append(f"agents/{a.name}: {k} missing")
        if "executors" not in fm:
            out.append(f"agents/{a.name}: executors missing (use [] with executors_reason when none exists)")
        elif not fm.get("executors") and not fm.get("executors_reason"):
            out.append(f"agents/{a.name}: executors is empty without executors_reason")
        owned = set(fm.get("owns_competencies") or [])
        for s in FULL:
            if s not in owned:
                out.append(f"agents/{a.name}: owns_competencies lacks {s}")
        body = a.read_text().split("# System prompt", 1)
        if len(body) == 2:
            for m in re.finditer(r"\bsee\s+(?:section\s+)?[\"'`]?([A-Z][^.\n\"'`]{3,40})", body[1]):
                tgt = m.group(1).strip()
                if tgt.lower().startswith(("the ", "a ")):
                    continue
                if not any(h.startswith(tgt[:12]) for h in headings(body[1])):
                    out.append(f"agents/{a.name}: bound text points outside itself ('see {tgt}')")
    return out


def command_findings(root):
    out = []
    for c in sorted((root / "commands").glob("*.md")):
        fm = frontmatter(c)
        if not isinstance(fm, dict):
            out.append(f"commands/{c.name}: frontmatter missing or does not parse")
            continue
        for k in COMMAND_KEYS:
            if k not in fm:
                out.append(f"commands/{c.name}: frontmatter lacks '{k}'")
        if fm.get("command") and fm["command"] != "/" + c.stem:
            out.append(f"commands/{c.name}: command '{fm['command']}' does not equal /{c.stem}")
        for k in ("tool", "template"):
            if fm.get(k) and not (root / fm[k]).is_file():
                out.append(f"commands/{c.name}: {k} '{fm[k]}' does not exist")
    return out


def hook_findings(root):
    out = []
    p = root / "hooks" / "claude-code-hooks.json"
    if not p.is_file():
        return out
    try:
        cfg = json.loads(p.read_text())
        for ev, groups in (cfg.get("hooks") or {}).items():
            for g in groups:
                for h in g.get("hooks", []):
                    cmd = h.get("command", "")
                    if cmd.endswith('.py"') or ".py" in cmd:
                        if not cmd.startswith("python3 "):
                            out.append(f"hooks/claude-code-hooks.json: {ev} command lacks the python3 prefix")
                    if ev == "Stop" and "preflight_refuse_scan.py" in cmd and "--hook" not in cmd:
                        out.append("hooks/claude-code-hooks.json: Stop command must pass --hook so the script reads transcript_path")
    except Exception as ex:
        out.append(f"hooks/claude-code-hooks.json: {ex}")
    return out


def is_stub(p):
    try:
        head = p.read_text(errors="ignore")[:600]
    except Exception:
        return False
    if p.suffix == ".json":
        return '"_factory_stub": true' in head
    if p.suffix == ".md":
        body = FM.sub("", head, count=1)
        return body.lstrip().startswith("<!-- factory:stub -->")
    return head.startswith("# factory:stub")


def hygiene_findings(root, leak=()):
    out = []
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if ".git" in rel.parts:
            continue
        if "__pycache__" in rel.parts or p.suffix == ".pyc":
            if p.name == "__pycache__" or p.suffix == ".pyc":
                out.append(f"stray cache: {rel}")
            continue
        if not p.is_file() or p.suffix not in TEXT_SUFFIXES:
            continue
        r = rel.as_posix()
        t = p.read_text(errors="ignore")
        frozen_record = _listed_in_frozen_manifest(p)
        if r not in SELF_EXEMPT:
            for rx, msg in (ABS_PATHS if frozen_record else OUTSIDE_POINTERS + ABS_PATHS):
                if rx.search(t):
                    out.append(f"{msg}: {r}")
        if leak:
            low = t.lower()
            for name in leak:
                if name in low:
                    out.append(f"leakage: '{name}' in {r}")
    return out


def _listed_in_frozen_manifest(path):
    """True when a sibling CHECKSUMS*.sha256 lists this file: a frozen record kept add-only.
    Pointer wording in frozen records is not rewritten (anatomy 3.11/3.12); later freezes
    carry a corrected copy. Absolute local paths are still errors."""
    for m in path.parent.glob("CHECKSUMS*.sha256"):
        for line in m.read_text(errors="ignore").splitlines():
            parts = line.split()
            if len(parts) >= 2 and parts[-1].lstrip("*").lstrip("./") == path.name:
                return True
    return False


def stub_files(root):
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*")
                  if p.is_file() and ".git" not in p.relative_to(root).parts and p.suffix in {".md", ".json", ".py", ".sha256"} and is_stub(p))


def register_field_findings(sk):
    """Anatomy 3.13: a job-skill register schema carries failure_mode_screen, gaps and reviewer."""
    schemas = sorted((sk / "templates").glob("*.schema.json"))
    if not schemas:
        return [f"{sk.name}: templates/ has no .schema.json for the machine-read register"]
    for s in schemas:
        try:
            props = json.loads(s.read_text()).get("properties", {})
        except Exception:
            continue
        if all(f in props for f in REGISTER_FIELDS):
            return []
    return [f"{sk.name}: no register schema in templates/ carries {', '.join(REGISTER_FIELDS)}"]


def integrated_report_checks(root, e):
    """Plugin-level integrated diligence report: command, template, schema, tool, tests, evals, wiring."""
    import hashlib
    cmd = root / "commands" / "dd-integrated-report.md"
    if not cmd.is_file():
        e("integrated report: commands/dd-integrated-report.md missing")
    else:
        t = cmd.read_text()
        for need in ("command:", "args:", "REQUIRES", "deal lead", "human only"):
            if need not in t:
                e(f"integrated report: command lacks '{need}'")
    tpl = root / "templates" / "integrated-diligence-report.md"
    sch = root / "templates" / "integrated-diligence-report.schema.json"
    if not tpl.is_file() or not sch.is_file():
        e("integrated report: template or schema missing")
    else:
        heads = [l for l in tpl.read_text().splitlines() if l.startswith("## ")]
        if len([h for h in heads if h[3:4].isdigit()]) != 8:
            e("integrated report: template must carry the eight numbered sections")
        try:
            sj = json.loads(sch.read_text())
            if sj.get("properties", {}).get("recommended_option", {}).get("type") != "null":
                e("integrated report: schema must fix recommended_option to null")
        except Exception as ex:
            e(f"integrated report: schema does not parse ({ex})")
    tool, test = root / "tools" / "assemble_report.py", root / "tools" / "test_assemble_report.py"
    if not tool.is_file() or not test.is_file():
        e("integrated report: tools/assemble_report.py or its tests missing")
    else:
        src = tool.read_text()
        for need in ("Deterministic", "R-STATUS", "ENGINEERING RULE", "team-set defaults", "R-CONF-5"):
            if need not in src:
                e(f"integrated report: tool docstring lacks '{need}'")
        for bad in ("import socket", "urllib", "import requests", "http.client"):
            if bad in src:
                e(f"integrated report: tool uses the network ({bad})")
    ev = root / "evals" / "dd-integrated-report"
    try:
        evs = json.loads((ev / "evals.json").read_text())["evals"]
        if len(evs) < 5:
            e("integrated report: fewer than five evals")
        for x in evs:
            for k in ("id", "prompt", "files", "expect", "must_not"):
                if k not in x:
                    e(f"integrated report eval {x.get('id')}: lacks {k}")
            for f in x.get("files", []):
                if not (ev / f).is_file():
                    e(f"integrated report eval {x.get('id')}: fixture missing {f}")
    except Exception as ex:
        e(f"integrated report: evals.json ({ex})")
    cs = ev / "CHECKSUMS.sha256"
    if not cs.is_file() or not (ev / "FREEZE.md").is_file():
        e("integrated report: CHECKSUMS.sha256 or FREEZE.md missing")
    else:
        for line in cs.read_text().splitlines():
            if not line.strip():
                continue
            h, _, name = line.partition("  ")
            fp = ev / name.strip()
            if not fp.is_file() or hashlib.sha256(fp.read_bytes()).hexdigest() != h:
                e(f"integrated report: checksum mismatch for {name.strip()}")
    for rel, word in (("README.md", "dd-integrated-report"), ("agents/bd-due-diligence-lead.md", "dd-integrated-report"),
                      ("skills/target-evaluation-due-diligence-capability-map/SKILL.md", "dd-integrated-report")):
        f = root / rel
        if f.is_file() and word not in f.read_text():
            e(f"integrated report: {rel} does not mention {word}")


def lint(root, leak=()):
    """Return (findings, notes, stubs)."""
    errs, notes = [], []
    e = errs.append
    try:
        pj = json.loads((root / ".claude-plugin/plugin.json").read_text())
    except Exception as ex:
        pj = {}
        e(f"plugin.json: {ex}")
    errs += plugin_json_findings(pj, root.name)
    for k in plugin_json_unknown_keys(pj):
        notes.append(f"plugin.json: key '{k}' is outside the anatomy; [CHECK] it against the plugin loader")
    for f in ["README.md", "connectors.md", WHY_THIS_AGENT]:
        if not (root / f).is_file():
            e(f"missing {f}")
    if not list((root / "commands").glob("*.md")):
        e("commands/: none")
    if not (root / "skills" / MAP / "SKILL.md").is_file():
        e("capability map missing")
    readme = (root / "README.md").read_text() if (root / "README.md").is_file() else ""
    errs += readme_findings(readme)
    rs = (pj.get("release_state") or "").lower()
    rr = release_state_of_readme(readme)
    if rs and rr and rr != rs:
        e(f"release_state: README says '{rr}', plugin.json says '{rs}'")
    if rs and rr is None:
        e("release_state: README status block states no release state")
    errs += agent_findings(root)
    errs += command_findings(root)
    errs += hook_findings(root)
    for f in sorted((root / "references").glob("*.md")) if (root / "references").is_dir() else []:
        errs += status_column_findings(f, f"references/{f.name}")
    # skills
    for sk in sorted((root / "skills").iterdir()):
        if not sk.is_dir():
            continue
        md = sk / "SKILL.md"
        if not md.is_file():
            e(f"{sk.name}: SKILL.md missing")
            continue
        fm = frontmatter(md)
        if not isinstance(fm, dict):
            e(f"{sk.name}: frontmatter does not parse")
            continue
        if fm.get("name") != sk.name or not NAME_RE.match(fm.get("name", "")) or len(fm.get("name", "")) > 64:
            e(f"{sk.name}: name must equal folder, lowercase-hyphen, <=64")
        d = " ".join(str(fm.get("description", "")).split())
        if not d or len(d) > 1024:
            e(f"{sk.name}: description missing or over 1024 characters ({len(d)})")
        meta = fm.get("metadata") or {}
        if str(meta.get("version")) != str(pj.get("version")):
            e(f"{sk.name}: metadata.version {meta.get('version')} != plugin.json version {pj.get('version')}")
        srs = str(meta.get("release_state") or "").split()
        if rs and srs and srs[0].strip(".,;:").lower() != rs:
            e(f"{sk.name}: metadata.release_state '{meta.get('release_state')}' disagrees with plugin.json '{pj.get('release_state')}'")
        text = md.read_text()
        if len(text.splitlines()) > 500:
            e(f"{sk.name}: SKILL.md over 500 lines")
        for f in sorted((sk / "references").glob("*.md")) if (sk / "references").is_dir() else []:
            if f.name == "grounding-register.md" and sk.name in CHAIN:
                continue  # chain_checks reports grounding-register statuses
            extra = GROUNDING_EXTRA if f.name == "grounding-register.md" else ()
            errs += status_column_findings(f, f"{sk.name}/references/{f.name}", extra)
        if sk.name in FULL:
            for k in FULL_META:
                if k not in meta:
                    e(f"{sk.name}: metadata.{k} missing")
            for f in FULL_FILES:
                if not (sk / f).is_file():
                    e(f"{sk.name}: {f} missing")
            for dd in FULL_DIRS:
                if not (sk / dd).is_dir() or not any((sk / dd).iterdir()):
                    e(f"{sk.name}: {dd}/ missing or empty")
            if not list((sk / "scripts").glob("test_*.py")):
                e(f"{sk.name}: scripts have no tests")
            ex = [p.name for p in (sk / "examples").glob("*")]
            if not any(n.startswith("good") for n in ex) or not any(n.startswith("poor") for n in ex):
                e(f"{sk.name}: examples need one good* and one poor*")
            if not list((sk / "tasks").glob("0*.md")):
                e(f"{sk.name}: tasks/ has no task cards")
            for need in ("agent alone", "human only"):
                if need not in text:
                    e(f"{sk.name}: steps table lacks autonomy value '{need}'")
            if "Method anchoring" not in text or "Quality bar" not in text or "Connectors" not in text:
                e(f"{sk.name}: SKILL.md lacks Method anchoring / Connectors / Quality bar")
            errs += register_field_findings(sk)
            if sk.name in CHAIN:
                chain_checks(sk, fm, e)
        elif sk.name in STUBS:
            if "DRAFT STUB" not in text:
                e(f"{sk.name}: DRAFT banner missing")
        for link in LINK.findall(text):
            if link.startswith(("http", "#", "mailto")):
                continue
            if not (sk / link).exists():
                e(f"{sk.name}: broken link {link}")
    for n in FULL + STUBS:
        if not (root / "skills" / n).is_dir():
            e(f"expected skill folder missing: {n}")
    integrated_report_checks(root, e)
    errs += hygiene_findings(root, leak)
    return errs, notes, stub_files(root)


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    leak = []
    if "--leakage-file" in argv:
        lf = argv[argv.index("--leakage-file") + 1]
        args = [a for a in args if a != lf]
        leak = [l.strip().lower() for l in Path(lf).read_text().splitlines() if l.strip()]
    root = Path(args[0]).resolve() if args else Path(__file__).resolve().parent.parent
    errs, notes, stubs = lint(root, leak)
    for x in errs:
        print("FAIL", x)
    for x in notes:
        print("NOTE", x)
    if stubs:
        print("stub (expected):")
        for s in stubs:
            print("  ", s)
    print(f"{len(errs)} finding(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
