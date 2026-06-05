from fastapi import FastAPI
# pyrefly: ignore [missing-import]
from crewai import LLM
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from routes import crew, audio, video, upload
import subprocess
import asyncio
import httpx
import logging
import os

load_dotenv()
logger = logging.getLogger(__name__)



#langtrace.init(api_key=os.getenv("LANGTRACE_API_KEY"))

# --- LLM Loaders ---
def load_nvidia_llm() -> LLM:
    return LLM(
        model="openrouter/nvidia/nemotron-nano-9b-v2:free",
        api_key=os.getenv("OPENROUTER_API_KEY"),
        base_url="https://openrouter.ai/api/v1",
        temperature=0
    )


def load_llama_llm() -> LLM:
    return LLM(
        model="openrouter/meta-llama/llama-3.1-8b-instruct",
        api_key=os.getenv("OPENROUTER_API_KEY"),
        base_url="https://openrouter.ai/api/v1",
        temperature=0
    )

def load_owl_alpha_llm() -> LLM:
    return LLM(
        model="openrouter/owl-alpha",
        api_key=os.getenv("OPENROUTER_API_KEY"),
        base_url="https://openrouter.ai/api/v1",
        temperature=0
    )

# --- Lifespan ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    # ----- STARTUP ----   
    app.state.llm_nvidia = load_nvidia_llm()
    app.state.llm_llama = load_llama_llm()
    app.state.llm_owl_alpha = load_owl_alpha_llm()
    print("✅ App is ready.")
    yield

    # ----- SHUTDOWN -----
    print("✅ App shutdown.")


# --- App ---
app = FastAPI(lifespan=lifespan)
app.include_router(crew.crew_router)
app.include_router(audio.Audio_router)
app.include_router(video.video_router)
app.include_router(upload.youtube_router)