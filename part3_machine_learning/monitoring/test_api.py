import json
from pathlib import Path
import requests
folder = Path(__file__).resolve().parent / 'deployment_artifacts'
response = requests.post('http://127.0.0.1:8000/predict', json=json.loads((folder/'sample_request.json').read_text()), timeout=60)
response.raise_for_status()
result = response.json()
print(result)
expected = json.loads((folder/'expected_prediction.json').read_text())['predicted_traffic_volume']
assert abs(result['predicted_traffic_volume'] - expected) < 0.1
bad = requests.post('http://127.0.0.1:8000/predict', json={'sequence': [[1.0]]}, timeout=60)
assert bad.status_code == 400
print('PASS: prediction matches notebook and invalid input rejected.')
