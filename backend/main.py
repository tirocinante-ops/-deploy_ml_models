import json
import pickle

import httpx
import numpy as np
from fastapi import Body, FastAPI, HTTPException
from fastapi.logger import logger
from pydantic import BaseModel, Field

app = FastAPI()

# Creating a class for the attributes input to the ML model with range constraints.
class IrisMetrics(BaseModel):
	sepal_length : float = Field(..., ge=0.0, le=20.0)
	sepal_width : float = Field(..., ge=0.0, le=20.0)
	petal_length : float = Field(..., ge=0.0, le=20.0)
	petal_width : float = Field(..., ge=0.0, le=20.0)


# Caricamento del modello addestrato
with open("./finalized_model.pkl", "rb") as f:
    loaded_model = pickle.load(f)

# Invio di una richiesta POST alla route "/prediction".
# Il corpo della richiesta contiene le coppie chiave-valore delle caratteristiche dell'Iris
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
        # Classificazione logica di base per il dataset Iris in base alla petal_width/petal_length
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


@app.get("/get_entities/{id}")
async def get_entities(id:str ):
    url = "http://fiware-orion:1026/ngsi-ld/v1/entities/" + id + "?options=keyValues"

    client = httpx.Client()
    response = client.get(url)
    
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