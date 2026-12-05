from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.errors import register_exception_handlers
from app.routers import (
    actions,
    auth,
    demo,
    events,
    imports,
    issues,
    mcp_proxy,
    procurement,
    projects,
    runs,
    tokens,
    workspace,
)

settings = get_settings()

app = FastAPI(title="Amber Cue API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)
app.include_router(auth.router)
app.include_router(workspace.router)
app.include_router(projects.router)
app.include_router(tokens.router)
app.include_router(imports.router)
app.include_router(procurement.router)
app.include_router(issues.router)
app.include_router(events.router)
app.include_router(runs.router)
app.include_router(actions.router)
app.include_router(demo.router)
app.include_router(mcp_proxy.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
