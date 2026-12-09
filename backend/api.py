"""Local HTTP interface for the Galactic checkpoint."""

from contextlib import asynccontextmanager
from pathlib import Path

import torch
from fastapi import FastAPI, HTTPException, Request
from starlette.concurrency import run_in_threadpool

from .galaxy.inference import GalaxyClassifier, InvalidImage

MAX_UPLOAD_BYTES = 8 * 1024 * 1024
CHECKPOINT = Path(__file__).resolve().parents[1] / "models" / "galaxy-cnn.pt"


@asynccontextmanager
async def lifespan(app: FastAPI):
    torch.set_num_threads(2)
    app.state.classifier = GalaxyClassifier(CHECKPOINT)
    yield


app = FastAPI(title="Galactic", lifespan=lifespan)


@app.post("/predict")
async def predict(request: Request):
    content = bytearray()
    async for chunk in request.stream():
        if len(content) + len(chunk) > MAX_UPLOAD_BYTES:
            raise HTTPException(413, "Choose an image under 8 MB.")
        content.extend(chunk)
    try:
        return await run_in_threadpool(request.app.state.classifier.predict, bytes(content))
    except InvalidImage as error:
        raise HTTPException(422, str(error)) from error
