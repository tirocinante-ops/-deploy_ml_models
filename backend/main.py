import json
import pickle

import httpx
from fastapi import Body, FastAPI
from fastapi.logger import logger
from pydantic import BaseModel

app = FastAPI()

# Creating a class for the attributes input to the ML model.
class IrisMetrics(BaseModel):
	sepal_length : float
	sepal_width : float
	petal_length : float
	petal_width : float


# Loading the trained model
with open("./finalized_model.pkl", "rb") as f:
    loaded_model = pickle.load(f)

# Sending a post request to the "/prediction" route with a request body. 
# The request body contains the key-value pairs of the Iris features
@app.post('/prediction')
def get_prediction(data: IrisMetrics):
    received = data.dict()
    sepal_length = received['sepal_length']
    sepal_width = received['sepal_width']
    petal_length = received['petal_length']
    petal_width = received['petal_width']
    
    pred_name = loaded_model.predict([[sepal_length, sepal_width, petal_length, petal_width]]).tolist()[0]
    return pred_name
    

@app.post('/subscription')
def subscription(data :dict = Body(...)):
    print(data)


@app.get("/get_entities/{id}")
async def get_entities(id:str ):
    url="http://orion.docker:1026/ngsi-ld/v1/entities/" +  id + "?options=keyValues"

    client = httpx.Client()
    response = client.get(url)
    
    logger.info(response.json())
    return response.json()

@app.patch("/prediction/{id}/{species}")
def notify_prediction(id:str, species:str):
    url = "http://orion.docker:1026/ngsi-ld/v1/entities/" + id + "/attrs/species"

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


# homepage route
@app.get("/")
def read_root():
	return {'message': 'This is the homepage of the API '}