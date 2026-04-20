from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routers.environment import router as environment_router
from config import settings
from db.init_db import initialize_database
from logging_config import setup_logging


setup_logging(settings.log_level)


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="Environmental Impact Analyzer API",
    version="1.0.0",
    description="API for environmental monitoring, impact scoring, and trend exploration.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(environment_router)


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Environmental Impact Analyzer API is running."}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

