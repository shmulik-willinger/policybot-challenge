"""Check that the submission folder is complete before you zip it. It checks form, not quality.

    uv run python challenge/check_submission.py
"""

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
problems: list[str] = []
notes: list[str] = []


def need(path: Path, what: str) -> bool:
    if not path.exists() or (path.is_file() and path.stat().st_size == 0):
        problems.append(f"Missing or empty: {path.relative_to(ROOT)} ({what})")
        return False
    return True


expected_ids = [
    turn["id"]
    for line in (ROOT / "challenge" / "questions.jsonl").read_text(encoding="utf-8").splitlines()
    if line.strip()
    for turn in json.loads(line)["turns"]
]

predictions = ROOT / "submission" / "predictions.jsonl"
if need(predictions, "output of challenge/run_blind.py"):
    rows = [json.loads(line) for line in predictions.read_text(encoding="utf-8").splitlines() if line.strip()]
    ids = [row.get("id") for row in rows]
    missing = [i for i in expected_ids if i not in ids]
    if missing:
        problems.append(f"predictions.jsonl is missing {len(missing)} turn(s), for example {missing[:3]}")
    errors = [row["id"] for row in rows if row.get("error")]
    if errors:
        notes.append(f"{len(errors)} turn(s) ended in an error and will be scored as wrong: {errors[:5]}")
    for field in ("answer", "sources", "needs_hr", "usage"):
        absent = [row["id"] for row in rows if not row.get("error") and row.get(field) is None]
        if absent:
            problems.append(f"'{field}' is null in {len(absent)} turn(s), for example {absent[:3]}")
    no_tokens = [
        row["id"]
        for row in rows
        if not row.get("error") and not all(k in (row.get("usage") or {}) for k in ("model", "calls", "input_tokens", "output_tokens"))
    ]
    if no_tokens:
        problems.append(f"usage lacks model, calls, input_tokens or output_tokens in {len(no_tokens)} turn(s)")

meta_path = ROOT / "submission" / "submission.yaml"
if need(meta_path, "your details, models, prices and time log"):
    meta = yaml.safe_load(meta_path.read_text(encoding="utf-8")) or {}
    if "@" not in str(meta.get("participant_id") or ""):
        problems.append("submission.yaml: participant_id must be the email address you registered with")
    models = meta.get("models") or []
    if not models:
        problems.append("submission.yaml: list at least one model")
    for model in models:
        for key in ("name", "input_usd_per_mtok", "output_usd_per_mtok"):
            if model.get(key) in (None, ""):
                problems.append(f"submission.yaml: model entry lacks {key}")
    time_log = meta.get("time_log_minutes") or {}
    if not any(time_log.values()):
        problems.append("submission.yaml: time_log_minutes is empty")

need(ROOT / "REPORT.md", "your report")
if (ROOT / "REPORT.md").exists() and "TODO" in (ROOT / "REPORT.md").read_text(encoding="utf-8"):
    problems.append("REPORT.md still contains TODO")
if need(ROOT / "transcripts", "your AI tool sessions"):
    if not any(p.is_file() and p.name != "README.md" for p in (ROOT / "transcripts").rglob("*")):
        problems.append("transcripts/ has no session files")
    need(ROOT / "transcripts" / "README.md", "which session is which, and the moments that mattered")
if (ROOT / ".env").exists():
    notes.append(".env exists. Make sure it is not in your zip.")

for note in notes:
    print(f"NOTE  {note}")
for problem in problems:
    print(f"FIX   {problem}")
print("\nSubmission folder looks complete." if not problems else f"\n{len(problems)} thing(s) to fix.")
sys.exit(1 if problems else 0)
