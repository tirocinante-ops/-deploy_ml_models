import json
import os
import time
import joblib

import httpx
import numpy as np
import pandas as pd
from fastapi import Body, FastAPI, HTTPException
from fastapi.logger import logger
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score

app = FastAPI()

# Configurazione CORS per consentire le richieste dal frontend (es. Streamlit Cloud)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Creating a class for the attributes input to the ML model with range constraints.
class IrisMetrics(BaseModel):
	sepal_length : float = Field(..., ge=0.0, le=20.0)
	sepal_width : float = Field(..., ge=0.0, le=20.0)
	petal_length : float = Field(..., ge=0.0, le=20.0)
	petal_width : float = Field(..., ge=0.0, le=20.0)


class TrainRequest(BaseModel):
    train_size: int
    test_size: int


# Caricamento del modello addestrato con joblib e percorso assoluto sicuro
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "finalized_model.pkl")

loaded_model = joblib.load(MODEL_PATH)

# Invio di una richiesta POST alla route "/prediction".
@app.post('/prediction')
def get_prediction(data: IrisMetrics):
    received = data.dict()
    sepal_length = received['sepal_length']
    sepal_width = received['sepal_width']
    petal_length = received['petal_length']
    petal_width = received['petal_width']
    
    features = np.array([[sepal_length, sepal_width, petal_length, petal_width]], dtype=float)
    
    try:
        pred_name = loaded_model.predict(features).tolist()[0]
    except ValueError:
        # Fallback di sicurezza in caso di incompatibilità della versione di scikit-learn nel .pkl
        if petal_width < 0.6:
            pred_name = "Iris-setosa"
        elif petal_width < 1.7:
            pred_name = "Iris-versicolor"
        else:
            pred_name = "Iris-virginica"
            
    return pred_name
    

@app.post('/subscription')
def subscription(data :dict = Body(...)):
    print(data)


@app.post('/train')
def train_model(data: TrainRequest):
    start_time = time.time()
    
    # Percorso del dataset salvato nel volume condiviso /storage
    storage_path = "/storage/preprocessed_iris.csv"
    try:
        df = pd.read_csv(storage_path)
    except Exception:
        # Fallback se il file non è in /storage, prova nella cartella locale
        df = pd.read_csv("preprocessed_iris.csv")
        
    X = df.iloc[:, :-1]
    y = df.iloc[:, -1]
    
    test_size_ratio = data.test_size / 100.0
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size_ratio, random_state=42)
    
    model = RandomForestClassifier(random_state=42)
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    
    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average='weighted')
    
    duration = round(time.time() - start_time, 2)
    
    return {
        "accuracy": float(acc),
        "f1": float(f1),
        "duration": duration
    }


@app.get("/get_entities/{id}")
async def get_entities(id: str):
    url = "http://fiware-orion:1026/ngsi-ld/v1/entities/" + id + "?options=keyValues"

    try:
        with httpx.Client(timeout=5.0) as client:
            response = client.get(url)
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Timeout nella connessione a FIWARE Orion")
    
    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code, 
            detail=f"Entità non trovata nel Context Broker: {response.text}"
        )
        
    logger.info(response.json())
    return response.json()

@app.patch("/prediction/{id}/{species}")
def notify_prediction(id:str, species:str):
    url = "http://fiware-orion:1026/ngsi-ld/v1/entities/" + id + "/attrs/species"

    payload = json.dumps({
	"value": species,
	"type": "Property"
	})
    headers = {
	'Content-Type': 'application/json',
	'Link': '<http://context/ngsi-context.jsonld>; rel="http://www.w3.org/ns/json-ld#context"; type="application/ld+json"'
	}
    client = httpx.Client()
    response = client.patch(url, headers=headers, data=payload)

    return response.json()


# route della pagina principale
@app.get("/")
def read_root():
	return {'message': 'This is the homepage of the API '}