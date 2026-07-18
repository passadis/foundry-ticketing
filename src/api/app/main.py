from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.logging_config import configure_logging
from app.routers import chat, health, tickets
from app.telemetry import configure_telemetry

settings = get_settings()
configure_logging(settings.log_level)
configure_telemetry(settings.applicationinsights_connection_string)

app = FastAPI(title="HelpDesk Copilot API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(chat.router)
app.include_router(tickets.router)
