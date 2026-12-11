"""Local HTTP interface for the Galactic checkpoint."""

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

import torch
from fastapi import FastAPI, HTTPException, Request
from starlette.concurrency import run_in_threadpool

from .galaxy.inference import GalaxyClassifier, InvalidImage
from .morphology.field import FieldScanner
from .morphology.inference import MorphologyClassifier

MAX_UPLOAD_BYTES = 8 * 1024 * 1024
MODELS = Path(__file__).resolve().parents[1] / "models"


@asynccontextmanager
async def lifespan(app: FastAPI):
    torch.set_num_threads(2)
    morphology = MorphologyClassifier(MODELS / "galaxy-morphology.pt")
    app.state.classifiers = {
        "merger": GalaxyClassifier(MODELS / "galaxy-cnn.pt"),
        "morphology": morphology,
        "field": FieldScanner(morphology),
    }
    yield


app = FastAPI(title="Galactic", lifespan=lifespan)


@app.post("/predict")
async def predict(request: Request, task: Literal["merger", "morphology", "field"] = "merger"):
    content = bytearray()
    async for chunk in request.stream():
        if len(content) + len(chunk) > MAX_UPLOAD_BYTES:
            raise HTTPException(413, "Choose an image under 8 MB.")
        content.extend(chunk)
    try:
        classifier = request.app.state.classifiers[task]
        return await run_in_threadpool(classifier.predict, bytes(content))
    except InvalidImage as error:
        raise HTTPException(422, str(error)) from error
