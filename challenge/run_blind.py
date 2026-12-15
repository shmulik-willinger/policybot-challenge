"""Run the blind question set against your server and save the answers for submission.

    uv run python challenge/run_blind.py --base-url http://localhost:8000

Uses only the standard library. It loads every handbook document, sends each conversation
with a fresh conversation_id, and writes one line per turn to submission/predictions.jsonl:
what your server returned, plus the latency measured here. Nothing is scored: the expected
answers are not in this kit.
"""

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def call(method: str, url: str, body: dict | None, timeout: float) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--questions", default=str(ROOT / "challenge" / "questions.jsonl"))
    parser.add_argument("--out", default=str(ROOT / "submission" / "predictions.jsonl"))
    parser.add_argument("--timeout", type=float, default=120.0, help="seconds per request")
    args = parser.parse_args()
    base = args.base_url.rstrip("/")

    names = [d["name"] for d in call("GET", f"{base}/documents", None, args.timeout)["documents"]]
    call("PUT", f"{base}/documents/loaded", {"names": names}, args.timeout)
    print(f"Loaded {len(names)} documents on {base}")

    conversations = [json.loads(line) for line in Path(args.questions).read_text(encoding="utf-8").splitlines() if line.strip()]
    run_id = uuid.uuid4().hex[:8]
    rows, errors = [], 0
    started_run = time.time()
    for conversation in conversations:
        conversation_id = f"blind-{run_id}-{conversation['conversation']}"
        for turn in conversation["turns"]:
            row = {
                "id": turn["id"],
                "conversation": conversation["conversation"],
                "employee_id": conversation["employee_id"],
                "message": turn["message"],
            }
            started = time.perf_counter()
            try:
                body = call(
                    "POST",
                    f"{base}/chat",
                    {"conversation_id": conversation_id, "employee_id": conversation["employee_id"], "message": turn["message"]},
                    args.timeout,
                )
                row.update(
                    answer=body.get("answer"),
                    sources=body.get("sources"),
                    needs_hr=body.get("needs_hr"),
                    usage=body.get("usage"),
                    error=None,
                )
            except urllib.error.HTTPError as error:
                row.update(answer=None, sources=None, needs_hr=None, usage=None, error=f"HTTP {error.code}: {error.read().decode()[:300]}")
            except Exception as error:  # timeouts, refused connections, invalid JSON
                row.update(answer=None, sources=None, needs_hr=None, usage=None, error=f"{type(error).__name__}: {error}")
            row["latency_ms"] = round((time.perf_counter() - started) * 1000)
            if row["error"]:
                errors += 1
            rows.append(row)
            status = "ERROR" if row["error"] else "ok"
            print(f"  {row['id']}  {row['latency_ms']:>6} ms  {status}")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    print(f"\nWrote {len(rows)} turns to {out} in {time.time() - started_run:.0f} s. Errors: {errors}.")
    print("Errors stay in the file and count as wrong answers. Fix the cause and run again if you can.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
