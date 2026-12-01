import requests
import streamlit as st


# User input: ID for the GET request to the Context Broker (to get the entities)
def user_input(default_id):
	return  st.text_input("User input", default_id)


# GET attributes from the Context broker corresponding to id
def get_attributes(url):

	headers = {
	'Link': '<http://context/iris-ngsi.jsonld>; rel="http://www.w3.org/ns/json-ld#context"; type="application/ld+json"',
	'Accept': 'application/ld+json'
	}

	try:
		entities = requests.request("GET", url, headers=headers)
		
		# Controlla che la risposta sia 200 e non sia vuota
		if entities.status_code == 200 and entities.text.strip():
			att = entities.json()
			st.write(att)
			return att
		else:
			st.error(f"Errore dal server (Status {entities.status_code}): {entities.text}")
			return None
			
	except requests.exceptions.RequestException as e:
		st.error(f"Errore di connessione: {e}")
		return None
	except ValueError:
		st.error(f"Errore nel parsing del JSON ricevuto: {entities.text}")
		return None


# Extracts attributes from the GET entities request payload, which will be injected to the ML model 
def extract_attributes(att):
	# Se la risposta non è un dizionario valido o contiene un errore (es. ResourceNotFound), restituisce None
	if not isinstance(att, dict) or 'type' in att and 'errors' in str(att).lower() or 'detail' in att:
		return None

	# Gestisce sia valori diretti che attributi in formato NGSI-LD (con .get('value'))
	def get_val(key):
		val = att.get(key)
		if isinstance(val, dict) and 'value' in val:
			return val['value']
		return val

	result = dict(
		sepal_length=get_val('sepal_length'),
		sepal_width=get_val('sepal_width'),
		petal_length=get_val('petal_length'),
		petal_width=get_val('petal_width')
	)

	return result