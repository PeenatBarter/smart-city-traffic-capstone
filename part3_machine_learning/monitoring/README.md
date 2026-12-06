# Task 6 — MLOps and deployment simulation

Copy your latest engineered CSV into this folder. Use the same Python environment for notebooks and API. Run all commands from this folder.

1. `python -m pip install -r requirements.txt`
2. Open and run `model_versioning.ipynb`. It trains two fresh LSTMs, logs and registers them, saves `model_versions.csv`, and exports the 32-unit/batch-64 candidate plus preprocessing and test data into `deployment_artifacts/`. Registry version numbers are assigned by MLflow, not hardcoded. Validation metrics compare the two models.
3. In a separate terminal run `mlflow ui --backend-store-uri sqlite:///mlflow.db` and open http://localhost:5000. View experiments and registered models.
4. Run `python -m uvicorn app:app --port 8000` and open http://127.0.0.1:8000/docs. The API accepts 24 rows of raw engineered features in the exact order returned by GET /. Rows must be consecutive hours, oldest first; the API does not independently verify timestamps. Only use trusted local model/scaler files.
5. In another terminal run `python test_api.py` to check a valid prediction and invalid input rejection.
6. Run `model_monitoring.ipynb` to simulate monitoring with held-out data and export PASS/ALERT results.