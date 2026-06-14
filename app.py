import logging
import os
import pickle
import sys
from pathlib import Path
from typing import Dict

import joblib
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel

from db import init_db, save_prediction, test_connection
from preprocessing import clean_text, preprocess_texts
import preprocessing

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

MODEL_PATH = os.getenv("MODEL_PATH", "./model.pkl")

app = FastAPI(title="Offensive Text Detector")

model = None


class CustomUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if module == '__main__':
            # Redirect __main__ references to preprocessing
            module = 'preprocessing'
        return super().find_class(module, name)


def load_model(path: str):
    if not Path(path).exists():
        raise FileNotFoundError(f"Model file not found: {path}")
    
    # Pre-populate sys.modules with the preprocessing module as __main__
    # to handle pickles that reference __main__.preprocess_texts
    import sys
    sys.modules['__main__'] = preprocessing
    
    try:
        return joblib.load(path)
    finally:
        # Restore __main__ if needed (for safety)
        if '__main__' in sys.modules and sys.modules['__main__'] is preprocessing:
            import __main__
            sys.modules['__main__'] = __main__


@app.on_event("startup")
async def startup_event():
    global model
    model = load_model(MODEL_PATH)
    init_db()
    logging.info("Modelo cargado y base de datos inicializada")


class PredictRequest(BaseModel):
    text: str


class PredictResponse(BaseModel):
    prediction: str
    confidence: float
    raw_prediction: int
    saved: bool


@app.get("/health", response_model=Dict[str, str])
async def health():
    db_status = "unavailable"
    try:
        db_status = test_connection()
    except Exception:
        db_status = "unavailable"
    status = "ok" if db_status == "connected" else "error"
    return {"status": status, "database": db_status}


@app.post("/predict", response_model=PredictResponse)
async def predict(payload: PredictRequest):
    if not payload.text or not payload.text.strip():
        raise HTTPException(status_code=422, detail="El texto no puede estar vacío")
    if model is None:
        raise HTTPException(status_code=503, detail="Modelo no disponible")

    cleaned = clean_text(payload.text)
    raw_pred = int(model.predict([cleaned])[0])
    probs = model.predict_proba([cleaned])[0]
    confidence = round(max(probs) * 100, 2)
    prediction = "OFFENSIVE" if raw_pred == 1 else "NOT OFFENSIVE"

    saved = save_prediction(
        text=payload.text,
        prediction=prediction,
        confidence=confidence,
        raw_prediction=str(raw_pred),
    )

    return PredictResponse(
        prediction=prediction,
        confidence=confidence,
        raw_prediction=raw_pred,
        saved=saved,
    )


@app.get("/", response_class=FileResponse)
async def root():
    path = Path(__file__).parent / "frontend" / "index.html"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Frontend no encontrado")
    return FileResponse(path)


@app.get("/favicon.ico")
async def favicon():
    icon_path = Path(__file__).parent / "frontend" / "favicon.ico"
    if icon_path.exists():
        return FileResponse(icon_path)
    return Response(status_code=204)
