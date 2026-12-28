# Network Security — Phishing Website Detection (MLOps Pipeline)

An end-to-end Machine Learning and MLOps pipeline for detecting phishing websites using 30 URL, domain, and HTML/JS security features across 11,055 records.

## Architecture Overview

1. **ETL & Data Ingestion (`push_data.py`, `networksecurity/components/data_ingestion.py`)**
   - Converts raw CSV records (`Network_data/phishingData.csv`) to JSON and loads them into MongoDB.
   - Extracts records from MongoDB and creates reproducible train/test splits.
2. **Data Validation & Drift Detection (`networksecurity/components/data_validation.py`)**
   - Validates dataset schema against `data_schema/schema.yaml`.
   - Performs statistical dataset drift detection using the two-sample Kolmogorov–Smirnov (`ks_2samp`) test (`p < 0.05`) and writes YAML drift reports.
3. **Data Transformation (`networksecurity/components/data_transformation.py`)**
   - Imputes missing values with `KNNImputer` inside a Scikit-learn `Pipeline` and persists `preprocessor.pkl` along with transformed NumPy arrays.
4. **Model Training & Experiment Tracking (`networksecurity/components/model_trainer.py`)**
   - Evaluates 5 classifiers (**Random Forest**, **Decision Tree**, **Gradient Boosting**, **Logistic Regression**, **AdaBoost**) with `GridSearchCV` (F1-score).
   - Logs train/test `f1_score`, `precision_score`, `recall_score`, and the best model to **MLflow / DagsHub**.
   - Exports production artifacts to `final_model/model.pkl` and `final_model/preprocessor.pkl`.
5. **FastAPI Inference & Training Service (`app.py`)**
   - `GET /` — Redirects to interactive Swagger UI (`/docs`).
   - `GET /train` — Executes the full `TrainingPipeline` (with optional S3 sync when `ENABLE_S3_SYNC=true`).
   - `POST /predict` — Accepts a CSV file upload, runs batch predictions, saves `prediction_output/output.csv`, and renders an HTML table (`templates/table.html`).

## Tech Stack

- **Language & ML:** Python, Scikit-learn, SciPy, Pandas, NumPy
- **Database:** MongoDB (`pymongo`)
- **Experiment Tracking:** MLflow, DagsHub
- **API & UI:** FastAPI, Uvicorn, Jinja2
- **Cloud (Optional):** AWS S3 (`ENABLE_S3_SYNC=true`)

## Setup & How to Run

1. **Configure Environment Variables**
   Ensure `.env` contains your MongoDB connection string:
   ```env
   MONGODB_URI=<your-mongodb-connection-string>
   ```
2. **Verify MongoDB Connection**
   ```powershell
   .\venv\python.exe test_mongodb.py
   ```
3. **Push Dataset to MongoDB** *(if not already inserted)*
   ```powershell
   .\venv\python.exe push_data.py
   ```
4. **Run the Training Pipeline (CLI)**
   ```powershell
   .\venv\python.exe main.py
   ```
5. **Start the FastAPI Server**
   ```powershell
   .\venv\python.exe app.py
   ```
   Open `http://localhost:8000` in your browser, go to **`POST /predict`**, and upload `valid_data/test.csv` to test batch predictions.
