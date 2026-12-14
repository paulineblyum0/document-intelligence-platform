
from fastapi import FastAPI

from app.api import health

app = FastAPI(
    title="Document Intelligence Platform",
    version="0.1.0",
)

app.include_router(health.router)



