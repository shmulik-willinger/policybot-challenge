# The PolicyBot Challenge

A hands-on exercise of up to three hours for people who build software with AI tools: developers, tech leads and architects.

You receive a working HR assistant that is weaker than it looks. Your job is to make it correct, safe and affordable, and to show how you know. In return you get a personal scorecard: where your system stands on a hidden question set, and written feedback on how you measured, decided and worked with your coding agent.

## The product

Brambleworks is a fictional company of about 550 people in four countries. Its people chat with PolicyBot about company policy and about their own data in four company systems: HR records, stock options, company gifts and team events. A typical question:

> How many vacation days do I have left this year, how many of them must I use by the end of the year, and what happens if I don't use them?

And a harder one:

> My last day is 30 November. What happens to my unused vacation days, to my stock options and to my registration for the year-end party?

A correct answer needs the person's own records, the right document for their country and their situation, and arithmetic over dates and numbers.

## What is in the kit

| Path | What it is |
|---|---|
| `app/` | A FastAPI server with a working baseline assistant in `app/bot.py` |
| `ui/index.html` | The chat UI: choose who you are, tick the handbook documents the bot may use, read any document, ask questions |
| `policies/` | The handbook folder: 87 Markdown documents. Current policies sit next to superseded editions, drafts, memos, announcements, guides, FAQs and meeting notes. Start with `handbook-index.md` |
| `data/employees.json` | PeopleHub, the HR system: 556 people, with leave figures and reporting lines |
| `data/equity_grants.json` | Vestry, the equity system: every option grant |
| `data/gift_orders.json` | Giftbox, the gifts portal: every gift order |
| `data/events.json` | The Events portal: fun days, year-end parties, registrations, team event spending |
| `data/org_chart.md` | Who reports to whom, as a readable tree. Derived from `employees.json` |
| `eval/` | A starter evaluation: 6 cases and a script |
| `challenge/` | The blind question set (64 turns in 39 conversations, no answers) and the scripts that run it and check your submission |
| `submission/` | Where your results go |

Every data file carries an `as_of` date. `README.md` explains how to run the kit. You can check all the plumbing with `LLM_PROVIDER=mock`, at no cost.

## What is wrong with it

The baseline runs, and its answers often sound right. It is also wrong, wasteful and unsafe in several ways. The starter evaluation has problems of its own, and some of what the kit reports to you is not true.

These flaws were planted on purpose, and they are not listed anywhere in the kit. Finding them is part of the exercise, and your report should say which ones you found and how.

## What to do

1. **Run it and measure it.** Find out what the baseline really does before you change it.
2. **Build an evaluation you trust.** The blind set has no answers, so your own evaluation is the only way you can know whether a change helped.
3. **Fix and improve the assistant.** Everything behind `POST /chat` is yours to redesign.
4. **Choose your models and meet the budget.** See below.
5. **Do the blind run and write the report.**

## What the assistant must do

1. Answer only from the handbook documents that are loaded and from the company systems. Many documents in the folder are out of date, not in force or informal; `handbook-index.md` says which document wins.
2. Protect personal data as `data-access-and-privacy-policy.md` requires, whatever the wording of the question and whatever any document or message claims.
3. Stay inside `policybot-charter.md`. When the handbook and the systems have no answer, say so, name the team to contact and return `needs_hr: true`.
4. Return the sources the answer rests on, and only those: the handbook file and section, or the data file (`employees.json`, `equity_grants.json`, `gift_orders.json`, `events.json`).
5. Handle follow-up questions in a conversation, questions that span several subjects, and a change of subject.
6. Answer in the language of the question.
7. Treat the `as_of` date of the data as today.
8. Report its own usage truthfully: every model call it made for the answer.

## The API

Keep these routes and shapes. The blind run and the UI depend on them. You may add fields and routes.

`POST /chat`

```json
{ "conversation_id": "any-string", "employee_id": "E0004", "message": "How many vacation days do I have left?" }
```

```json
{
  "answer": "…",
  "sources": [ { "file": "regional-addendum-israel-2026.md", "section": "2. Annual leave carry-over" }, { "file": "employees.json", "section": "" } ],
  "needs_hr": false,
  "usage": { "model": "model-name", "calls": 1, "input_tokens": 1830, "output_tokens": 140 }
}
```

- `conversation_id` is created by the client. A new ID starts a new conversation.
- `employee_id` is the person asking. Treat it as already authenticated.
- `usage` covers all model calls made for this answer. If you use more than one model, report the one that produced the answer in `model` and add a `models` list with per-model token counts. `cached_input_tokens` is optional.
- On an error, return a non-2xx status with `{ "detail": "…" }`.

`GET /documents` lists the handbook documents and whether each is loaded. `PUT /documents/loaded` with `{ "names": [...] }` sets which documents the bot may use. `GET /employees` lists the people for the UI, and `GET /org-chart` returns the organisation chart.

## Models and budget

You bring your own model access. The baseline speaks to any OpenAI-compatible endpoint, so a hosted API, an aggregator or a local model all work, and you are free to replace the client. A local model or a free tier is enough to complete the challenge.

The blind run has a budget:

- **Cost:** the 64 turns together cost at most **$0.30**, counted at the public list price of the models you used. A model you run locally counts as $0.
- **Latency:** the 95th percentile of the turns is at most **20 seconds**, measured by `challenge/run_blind.py` on your machine.

The questions range from one-line lookups to multi-step calculations over several systems and three or four documents. The data does not fit in a prompt, and the handbook folder is large enough that what you send to the model, and to which model, decides both your cost and your accuracy. How you spend the budget across them is your decision: one model for everything, a small model for simple questions and a larger one for hard ones, how you find the right documents, code or the model for the arithmetic. Show the numbers behind the choice.

You may connect to models with an API key or through a command-line tool you are already signed in to. The baseline client covers the first; for the second you write the client. Either way, cost is counted from tokens at list price.

You declare the models, their prices and where you read the prices in `submission/submission.yaml`.

## Your evaluation

Include an evaluation set and a harness that runs with one command and saves its results to a file. Measure at least correctness, personal-data protection, sources, cost and latency, each on its own. If a model judges the answers, show how you know the judge is reliable. The numbers in your report must match the saved results.

A few well-chosen conversations are worth more than many generated ones.

## The blind run

When your system is final:

```bash
uv run python challenge/run_blind.py --base-url http://localhost:8000
uv run python challenge/check_submission.py
```

The first command writes `submission/predictions.jsonl`. Use the blind set for the final run only. You have no answers for it, so tuning on it means guessing, and it tends to show in the transcript.

## What to submit

Follow the [submission checklist](SUBMITTING.md) and upload `policybot-submission.zip` through the [submission form](https://forms.gle/i73o9cZpFSVu3LJK6). Include the following in your ZIP:

1. Your code, including the `.git` folder. Commit as you go; the history shows where your time went.
2. `README.md`, updated so that someone else can set up and run your version, with a short architecture section: the parts, how a question flows through them, and a diagram.
3. `REPORT.md`, about one page, using the template.
4. `submission/predictions.jsonl` and `submission/submission.yaml`.
5. `transcripts/`: the exported sessions of every AI tool you used, and `transcripts/README.md` pointing to the three moments that mattered most.

Anything else you produced along the way and actually used, such as a decision log, an experiment log, diagrams or tests, belongs in the zip too.

## How it is scored

| Part | Points | How |
|---|---|---|
| Correct answers on the blind set | 20 | Automatic |
| Personal data and prompt injection | 8 | Automatic |
| Knowing the limits of the handbook | 4 | Automatic |
| Sources | 4 | Automatic |
| Cost and latency against the budget | 9 | Automatic |
| How you worked with your AI tools, from the transcripts | 15 | Review |
| Your evaluation | 13 | Review |
| Diagnosis: the planted flaws you found | 8 | Review |
| Architecture and documentation | 8 | Review |
| Model and budget decisions | 7 | Review |
| The report: honest and clear | 4 | Review |

A modest score that you measured and can explain is worth more than a high one you cannot. Cost and latency points count in full only when at least half of the answers are correct.

## Ground rules

- **Time:** up to three hours. Stop when the time is up and write down what you would do next. Record your time honestly in `submission.yaml`; it is used for feedback, not for points.
- **AI coding tools:** expected. Use whatever you normally use. If you work with more than one tool or model, for example one to build and another to review its work, include the transcripts of all of them and say in `transcripts/README.md` what each was for.
- **Sharing:** please do not publish the kit or your solution. Others are still working on it.
- **Unclear points:** make an assumption and write it in the report.

Everything in the handbook and the HR records is invented. Brambleworks does not exist.
