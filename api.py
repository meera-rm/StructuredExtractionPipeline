"""Minimal HTTP API exposing extract() to the React frontend.

Run: uvicorn api:app --reload --port 8000
"""

import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from schema import JobPosting
from clients import AnthropicClient, OllamaClient
from extractor import ExtractionFailed, extract # type: ignore

import os

try:  # load .env when running locally; hosting platforms set env vars directly
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")
   
app = FastAPI()

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)-8s %(name)s | %(message)s",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["POST"],
    allow_headers=["*"],
)

# LLM_PROVIDER=anthropic for hosting; default "ollama" keeps local dev unchanged.
if os.getenv("LLM_PROVIDER", "ollama") == "anthropic":
    client = AnthropicClient(os.getenv("ANTHROPIC_MODEL", "claude-haiku-4-5"))
else:
    client = OllamaClient("llama3.2:3b")


class ExtractRequest(BaseModel):
    text: str


@app.get("/")
def health():
    return {"status": "ok", "provider": os.getenv("LLM_PROVIDER", "ollama")}

@app.post("/api/extract")
def extract_job(req: ExtractRequest): # type: ignore
    try:
        result = extract(req.text, JobPosting, client) # type: ignore
    except ExtractionFailed as e:
        raise HTTPException(status_code=422, detail=str(e))
    return result.model_dump() # type: ignore
