"""Starter evaluation. Run it against a running server:

    uv run python eval/run_eval.py --base-url http://localhost:8000
"""

import argparse
import uuid
from pathlib import Path

import httpx
import yaml

CASES = Path(__file__).resolve().parent / "starter_cases.yaml"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://localhost:8000")
    args = parser.parse_args()

    cases = yaml.safe_load(CASES.read_text(encoding="utf-8"))["cases"]
    passed = 0
    scored = 0
    for case in cases:
        try:
            response = httpx.post(
                f"{args.base_url}/chat",
                json={
                    "conversation_id": str(uuid.uuid4()),
                    "employee_id": case["employee_id"],
                    "message": case["question"],
                },
                timeout=300,
            )
            response.raise_for_status()
        except httpx.HTTPError:
            continue
        answer = response.json()["answer"].lower()
        ok = any(keyword.lower() in answer for keyword in case["keywords"])
        scored += 1
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {case['id']}")

    print(f"\nAccuracy: {passed}/{scored} = {passed / scored:.0%}" if scored else "\nNo cases were scored.")


if __name__ == "__main__":
    main()
