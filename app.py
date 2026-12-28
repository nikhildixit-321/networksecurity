import os
import sys
import certifi
import pandas as pd
from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from fastapi.templating import Jinja2Templates
from starlette.responses import RedirectResponse
from uvicorn import run as app_run

from networksecurity.exception.exception import NetworkSecurityException
from networksecurity.pipeline.training_pipeline import TrainingPipeline
from networksecurity.utils.main_utils.utils import load_object
from networksecurity.utils.ml_utils.model.estimator import NetworkModel

ca = certifi.where()
load_dotenv()

app = FastAPI(
    title="Network Security - Phishing Detection API",
    description="End-to-end ML pipeline and inference service for phishing website detection.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

templates = Jinja2Templates(directory="templates")


@app.get("/", tags=["authentication"])
async def index():
    return RedirectResponse(url="/docs")


@app.get("/train", tags=["training"])
def train_route():
    try:
        train_pipeline = TrainingPipeline()
        train_pipeline.run_pipeline()
        return Response("Training successful")
    except Exception as e:
        raise NetworkSecurityException(e, sys)


@app.post("/predict", tags=["prediction"])
async def predict_route(request: Request, file: UploadFile = File(...)):
    try:
        model_path = "final_model/model.pkl"
        preprocessor_path = "final_model/preprocessor.pkl"
        if not os.path.exists(model_path) or not os.path.exists(preprocessor_path):
            raise HTTPException(
                status_code=503,
                detail="Model artifacts are unavailable. Run /train before requesting predictions.",
            )

        df = pd.read_csv(file.file)
        if df.empty:
            raise HTTPException(
                status_code=400,
                detail="Uploaded CSV file is empty.",
            )

        feature_df = df.drop(columns=["Result"], errors="ignore")
        preprocessor = load_object(preprocessor_path)
        final_model = load_object(model_path)
        network_model = NetworkModel(preprocessor=preprocessor, model=final_model)
        y_pred = network_model.predict(feature_df)

        df["predicted_column"] = y_pred
        os.makedirs("prediction_output", exist_ok=True)
        df.to_csv("prediction_output/output.csv", index=False)
        table_html = df.to_html(classes="table table-striped")
        return templates.TemplateResponse(
            request=request,
            name="table.html",
            context={"table": table_html},
        )
    except HTTPException:
        raise
    except Exception as e:
        raise NetworkSecurityException(e, sys)


if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    app_run(app, host=host, port=port)
