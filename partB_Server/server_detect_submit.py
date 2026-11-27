# server_detect_submit.py —serve a Hugging Face detector
# Run with:  uvicorn server_detect_submit:app --reload
# Then:      http://127.0.0.1:8000/docs
import io
import time

import torch
from fastapi import FastAPI, File, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel
from transformers import AutoImageProcessor, AutoModelForObjectDetection

MODEL_NAME = "hustvl/yolos-tiny"
FLOOR = 0.10        # the client decides what to show

app = FastAPI(title="Object Detection Server — Week 12 Assignment")


# --- schemas first (the API contract) -----------------------------------
class Box(BaseModel):
    xmin: float
    ymin: float
    xmax: float
    ymax: float


class Detection(BaseModel):
    label: str
    score: float
    box: Box


class Detections(BaseModel):
    """The RESPONSE contract. `seconds` lets a client tell a slow model from a
    slow network."""
    width: int
    height: int
    seconds: float
    detections: list[Detection]


# --- load once, at startup ----------------------------------------------
# `uvicorn` from any folder works. 
processor = AutoImageProcessor.from_pretrained(MODEL_NAME)
model = AutoModelForObjectDetection.from_pretrained(MODEL_NAME).eval()


@app.get("/health")
def health():
    return {"status": "ok", "model": MODEL_NAME,
            "labels": len(model.config.id2label)}


@app.post("/detect", response_model=Detections)
def detect(file: UploadFile = File(...)):
    # A request with NO file never reaches this line: FastAPI answers 422
    # because the schema says a file is required.

    try:
        image = Image.open(io.BytesIO(file.file.read())).convert("RGB")
    except UnidentifiedImageError:
        raise HTTPException(
            status_code=400,
            detail="That file is not an image this server can read.",
        )

    start = time.perf_counter()
    with torch.no_grad():
        outputs = model(**processor(images=image, return_tensors="pt"))
    result = processor.post_process_object_detection(
        outputs, threshold=FLOOR, target_sizes=[image.size[::-1]]
    )[0]
    seconds = time.perf_counter() - start

    found = [
        {
            "label": model.config.id2label[int(label)],
            "score": float(score),
            "box": dict(zip(("xmin", "ymin", "xmax", "ymax"),
                            (float(v) for v in box))),
        }
        for score, label, box in zip(
            result["scores"], result["labels"], result["boxes"]
        )
    ]
    found.sort(key=lambda d: d["score"], reverse=True)

    return {
        "width": image.width,
        "height": image.height,
        "seconds": seconds,
        "detections": found,
    }