"""The handbook documents and the exports of the four company systems, held in memory.

    employees.json      PeopleHub      HR records
    equity_grants.json  Vestry         option grants
    gift_orders.json    Giftbox        gifts
    events.json         Events portal  events, registrations, team event spending
"""

import json

from . import config

_documents: dict[str, str] = {}
_loaded: set[str] = set()
_systems: dict[str, dict] = {}


def init() -> None:
    _documents.clear()
    for path in sorted(config.POLICIES_DIR.glob("*.md")):
        _documents[path.name] = path.read_text(encoding="utf-8")
    _loaded.clear()
    _loaded.update(_documents)
    _systems.clear()
    for name in ("employees", "equity_grants", "gift_orders", "events"):
        _systems[name] = json.loads((config.DATA_DIR / f"{name}.json").read_text(encoding="utf-8"))


def title(text: str) -> str:
    first = text.lstrip().splitlines()[0] if text.strip() else ""
    return first.lstrip("# ").strip()


def status(text: str) -> str:
    for line in text.splitlines()[:6]:
        if line.startswith("Status:"):
            return line[len("Status:"):].strip()
    return ""


def list_documents() -> list[dict]:
    return [
        {"name": name, "title": title(text), "status": status(text), "loaded": name in _loaded, "chars": len(text)}
        for name, text in _documents.items()
    ]


def get_document(name: str) -> str | None:
    return _documents.get(name)


def set_loaded(names: list[str]) -> list[str]:
    unknown = [n for n in names if n not in _documents]
    if unknown:
        raise KeyError(", ".join(unknown))
    _loaded.clear()
    _loaded.update(names)
    return sorted(_loaded)


def loaded_documents() -> dict[str, str]:
    return {name: text for name, text in _documents.items() if name in _loaded}


def as_of() -> str:
    return _systems["employees"]["as_of"]


def employees() -> list[dict]:
    return _systems["employees"]["employees"]


def employee(employee_id: str) -> dict | None:
    return next((e for e in employees() if e["id"] == employee_id), None)


def grants() -> list[dict]:
    return _systems["equity_grants"]["grants"]


def gift_orders() -> list[dict]:
    return _systems["gift_orders"]["orders"]


def events() -> list[dict]:
    return _systems["events"]["events"]


def team_event_spend() -> list[dict]:
    return _systems["events"]["team_event_spend"]


def org_chart() -> str:
    return (config.DATA_DIR / "org_chart.md").read_text(encoding="utf-8")
