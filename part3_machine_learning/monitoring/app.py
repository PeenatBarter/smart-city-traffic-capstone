from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from tensorflow.keras.models import load_model

folder = Path(__file__).resolve().parent / 'deployment_artifacts'
config = json.loads((folder/'model_config.json').read_text())
model = load_model(folder/'traffic_lstm.keras', compile=False)
feature_scaler = joblib.load(folder/'feature_scaler.pkl')
target_scaler = joblib.load(folder/'target_scaler.pkl')
app = FastAPI(title='Traffic Prediction API')

class TrafficInput(BaseModel):
    sequence: list[list[float]]

def congestion_level(volume):
    if volume < 4500:
        return 'Low'
    elif volume <= 5500:
        return 'Medium'
    return 'High'

@app.get('/')
def home():
    return {'status': 'running', 'model_version': config['version'], 'features': config['features'], 'lookback': config['lookback']}

@app.post('/predict')
def predict(data: TrafficInput):
    try:
        sequence = np.asarray(data.sequence, dtype=float)
    except ValueError:
        raise HTTPException(400, 'All rows must have the same number of features.')
    if sequence.shape != (config['lookback'], len(config['features'])) or not np.isfinite(sequence).all():
        raise HTTPException(400, 'Invalid sequence shape or non-finite values.')
    scaled = feature_scaler.transform(pd.DataFrame(sequence, columns=config['features']))
    prediction = model.predict(scaled[None, :, :], verbose=0)
    volume = float(target_scaler.inverse_transform(prediction)[0, 0])
    return {'predicted_traffic_volume': round(volume, 2), 'congestion_level': congestion_level(volume), 'model_version': config['version']}
