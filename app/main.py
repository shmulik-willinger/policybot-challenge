"""HTTP API. Keep the request and response shapes of these routes: the blind run uses them."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from . import bot, config, data


@asynccontextmanager
async def lifespan(_: FastAPI):
    data.init()
    yield


app = FastAPI(title="PolicyBot", lifespan=lifespan)


class ChatRequest(BaseModel):
    conversation_id: str
    employee_id: str
    message: str


class LoadedRequest(BaseModel):
    names: list[str]


@app.get("/")
def ui():
    return FileResponse(config.UI_FILE)


@app.get("/health")
def health():
    return {"status": "ok", "llm_provider": config.LLM_PROVIDER, "llm_model": config.LLM_MODEL or None}


@app.get("/employees")
def employees():
    return {
        "as_of": data.as_of(),
        "employees": [
            {"id": e["id"], "name": e["name"], "role": e["role"], "team": e["team"], "office": e["office"],
             "employment_type": e["employment_type"]}
            for e in data.employees()
        ],
    }


@app.get("/org-chart")
def org_chart():
    return {"name": "org_chart.md", "text": data.org_chart()}


@app.get("/documents")
def documents():
    return {"documents": data.list_documents()}


@app.get("/documents/{name}")
def document(name: str):
    text = data.get_document(name)
    if text is None:
        raise HTTPException(404, f"No document named {name}")
    return {"name": name, "text": text}


@app.put("/documents/loaded")
def set_loaded(request: LoadedRequest):
    try:
        return {"loaded": data.set_loaded(request.names)}
    except KeyError as error:
        raise HTTPException(404, f"Unknown document(s): {error.args[0]}")


@app.post("/chat")
def chat(request: ChatRequest):
    if not request.message.strip():
        raise HTTPException(422, "message is empty")
    if data.employee(request.employee_id) is None:
        raise HTTPException(404, f"No employee with id {request.employee_id}")
    return bot.answer(request.conversation_id, request.employee_id, request.message)
