from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import APP_NAME, APP_VERSION
from app.db.init_db import init_db
from app.api.campaigns import router as campaign_router


@asynccontextmanager
async def lifespan(app: FastAPI):

    init_db()

    yield


app = FastAPI(
    title=f"{APP_NAME} API",
    description="AI Recruitment Intelligence Platform",
    version=APP_VERSION,
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(campaign_router)


@app.get("/")
def root():

    return {
        "application": APP_NAME,
        "status": "running"
    }


@app.get("/health")
def health_check():

    return {"status": "healthy"}


from app.api.candidates import router as candidate_router

app.include_router(candidate_router)


from contextlib import asynccontextmanager
from app.api.analysis import router as analysis_router
from app.services.analysis_service import recover_interrupted_jobs

app.include_router(analysis_router)

previous_lifespan = app.router.lifespan_context

@asynccontextmanager
async def analysis_lifespan(application):
    async with previous_lifespan(application) as state:
        recover_interrupted_jobs()
        yield state

app.router.lifespan_context = analysis_lifespan


from app.api.feasibility import router as feasibility_router

app.include_router(feasibility_router)


from app.api.publishing import router as publishing_router

app.include_router(publishing_router)
