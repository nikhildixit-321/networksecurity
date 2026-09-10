import sys
import os 
import certifi
ca = certifi.where()

from dotenv import load_dotenv
load_dotenv()

mongo_db_url = os.getenv("MONGODB_URI")
import pymongo


from networksecurity.exception.exception import NetworkSecurityException
from networksecurity.logging.logger import logging
from networksecurity.pipeline.training_pipeline import TrainingPipeline
from networksecurity.utils.main_utils.utils import load_object
from networksecurity.utils.ml_utils.model.estimator import NetworkModel

from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from uvicorn import run as app_run
from fastapi.responses import Response
from starlette.responses import RedirectResponse
import pandas as pd

app = FastAPI()
origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins = origins,
    allow_credentials = False,
    allow_methods = ["*"],
    allow_headers = ["*"]
)
from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory="templates")
@app.get('/',tags=["authentication"])
async def index():
    return RedirectResponse(url = "/docs")

@app.get('/train')
def train_route():
    try:
        train_pipeline = TrainingPipeline()
        train_pipeline.run_pipeline()
        return Response("Training successful")
    except Exception as e:
        raise NetworkSecurityException(e,sys)

@app.post("/predict")
async def predict_route(request: Request,file: UploadFile = File(...)):
    try:
        model_path = "final_model/model.pkl"
        preprocessor_path = "final_model/preprocessor.pkl"
        if not os.path.exists(model_path) or not os.path.exists(preprocessor_path):
            raise HTTPException(
                status_code=503,
                detail="Model artifacts are unavailable. Run /train before requesting predictions.",
            )
        df=pd.read_csv(file.file)
        #print(df)
        preprocesor=load_object(preprocessor_path)
        final_model=load_object(model_path)
        network_model = NetworkModel(preprocessor=preprocesor,model=final_model)
        print(df.iloc[0])
        y_pred = network_model.predict(df)
        print(y_pred)
        df['predicted_column'] = y_pred
        print(df['predicted_column'])
        #df['predicted_column'].replace(-1, 0)
        #return df.to_json()
        os.makedirs("prediction_output", exist_ok=True)
        df.to_csv("prediction_output/output.csv", index=False)
        table_html = df.to_html(classes='table table-striped')
        #print(table_html)
        return templates.TemplateResponse("table.html", {"request": request, "table": table_html})
        
    except HTTPException:
        raise
    except Exception as e:
        raise NetworkSecurityException(e,sys)


if __name__=="__main__":
    app_run(app,host = "localhost",port = 8000)
