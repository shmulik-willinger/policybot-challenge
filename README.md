# PolicyBot Challenge

An assistant for the fictional company Brambleworks. Its people ask about company policy and about their own leave, stock options, gifts and team events. Start with the [challenge brief](BRIEF.md).

**Up to 3 hours** · 64 blind questions · $0.30 total model budget · 20 seconds p95 latency

Use the setup and run commands below to try the baseline for free. When you finish, follow the [submission checklist](SUBMITTING.md).

> Participant: this file describes the baseline as you received it. Update it so that it describes your version, replace every `TODO`, and delete this line.

## Architecture

TODO: the parts of your version, how one question flows through them, and a diagram (Mermaid renders on most Markdown viewers).

## Setup

Install [uv](https://docs.astral.sh/uv/) and Git. This project uses Python 3.11 or newer. Run these commands from the extracted project folder.

```bash
git init && git add -A && git commit -m "Kit as received"   # if you downloaded a zip; your history is part of the submission
uv sync
cp .env.example .env
```

With `LLM_PROVIDER=mock` in `.env` the server runs without a model and returns canned text. To use a real model, set `LLM_PROVIDER=openai_compat` and fill in `LLM_BASE_URL`, `LLM_API_KEY` and `LLM_MODEL` for any OpenAI-compatible endpoint.

TODO: which models your version uses, what to install or pull, and which variables to set.

## Run

```bash
uv run uvicorn app.main:app --port 8000
```

Open <http://localhost:8000/>. Choose who you are in the sidebar (type a name or an ID), tick the documents the bot may use, and ask. The sidebar also opens the organisation chart and any handbook document.

```bash
curl -s -X POST http://localhost:8000/chat \
  -H 'Content-Type: application/json' \
  -d '{"conversation_id": "demo-1", "employee_id": "E0004", "message": "How many vacation days do I have left?"}'
```

## Evaluation

The starter evaluation:

```bash
uv run python eval/run_eval.py --base-url http://localhost:8000
```

TODO: the single command that runs your evaluation, where the cases are, where the results are saved and how to read them.

## Blind run and submission

```bash
uv run python challenge/run_blind.py --base-url http://localhost:8000
uv run python challenge/check_submission.py
```

Follow the [submission checklist](SUBMITTING.md), then [upload your ZIP using the submission form](https://forms.gle/i73o9cZpFSVu3LJK6).

## Design notes

TODO: two or three lines on your approach. The detail goes in `REPORT.md`.
