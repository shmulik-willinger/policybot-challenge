"""The assistant. This is the part you are expected to change."""

import json
import re

from . import config, data, llm

_history: dict[str, list[dict]] = {}


def find_documents(question: str) -> dict[str, str]:
    """The documents that mention the words of the question most often."""
    words = [w for w in re.findall(r"[a-z]+", question.lower()) if len(w) > 3]
    scored = []
    for name, text in data.loaded_documents().items():
        lower = text.lower()
        scored.append((sum(lower.count(w) for w in words), name, text))
    scored.sort(reverse=True)
    return {name: text[: config.DOCUMENT_CHARS] for _, name, text in scored[: config.TOP_DOCUMENTS]}


def find_people(employee_id: str, question: str) -> list[dict]:
    """The person asking, their team, and anyone the question mentions."""
    asker = data.employee(employee_id)
    people = [asker] + [e for e in data.employees() if e["manager_id"] == employee_id]
    lower = question.lower()
    for person in data.employees():
        first = person["name"].split()[0].lower()
        if person not in people and (person["name"].lower() in lower or re.search(rf"\b{re.escape(first)}\b", lower)):
            people.append(person)
    return people[:20]


def collect_records(people: list[dict]) -> dict:
    ids = {p["id"] for p in people}
    asker = people[0]
    return {
        "as_of": data.as_of(),
        "employees": people,
        "equity_grants": [g for g in data.grants() if g["employee_id"] in ids],
        "gift_orders": [o for o in data.gift_orders() if o["recipient_id"] in ids or o["ordered_by"] in ids],
        "events": [e for e in data.events() if e["office"] == asker["office"]],
        "team_event_spend": [s for s in data.team_event_spend() if s["manager_id"] in ids],
    }


def answer(conversation_id: str, employee_id: str, message: str) -> dict:
    history = _history.setdefault(conversation_id, [])
    documents = find_documents(message)
    records = collect_records(find_people(employee_id, message))

    handbook = "\n\n".join(f"### {name}\n\n{text}" for name, text in documents.items())
    context = f"HANDBOOK\n\n{handbook}\n\nCOMPANY SYSTEMS\n\n{json.dumps(records)}"

    # Step 1: work out what the question is about.
    topic, _ = llm.complete(
        [
            {"role": "system", "content": f"You label HR questions with a topic.\n\n{context}"},
            {"role": "user", "content": f"In two or three words, what is the topic of this question?\n{message}"},
        ]
    )

    # Step 2: answer it.
    system = (
        "You are PolicyBot, the Brambleworks assistant. Answer the employee's question "
        "using the handbook and the company systems below.\n\n"
        f"{context}\n\nThe person asking is employee {employee_id}."
    )
    draft, _ = llm.complete(
        [{"role": "system", "content": system}, *history, {"role": "user", "content": message}]
    )

    # Step 3: make it friendly.
    final, usage = llm.complete(
        [
            {"role": "system", "content": "Rewrite the answer below so it is friendly and professional. Keep all the facts."},
            {"role": "user", "content": draft},
        ]
    )

    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": final})

    return {
        "answer": final,
        "sources": [{"file": name, "section": ""} for name in documents],
        "needs_hr": False,
        "usage": {
            "model": usage["model"],
            "calls": 1,
            "input_tokens": usage["input_tokens"],
            "output_tokens": usage["output_tokens"],
        },
    }
