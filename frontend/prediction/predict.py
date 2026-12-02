import json

import requests
import streamlit as st


# ML model prediction function using the prediction API request
def predict(result): 
	 
	header = {'Content-Type': 'application/json'}
	# Legge l'indirizzo dinamico dai secrets di Streamlit Cloud (ngrok) con fallback locale
	base_url = st.secrets.get("API_URL", "http://backend.docker:8000")
	url3 = f"{base_url}/prediction"

	payload = json.dumps(result)
	
	response = requests.request("POST", url3, headers=header, data=payload)
	response = response.text

	return response


#notify context broker of Prediction attribute (Potability) update 
def notify_pred(id: str , resp: str):
	base_url = st.secrets.get("API_URL", "http://backend.docker:8000")
	url_notification = f"{base_url}/prediction/{id}/{resp}"

	response = requests.request("PATCH", url_notification)

	return response.text