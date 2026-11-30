import requests
import streamlit as st


# User input: ID for the GET request to the Context Broker (to get the entities)
def user_input(default_id):
	return  st.text_input("User input", default_id)


# GET attributes from the Context broker corresponding to id
def get_attributes(url):

	#url="http://backend.docker:8000/get_entities/" + id

	headers = {
	'Link': '<http://context/iris-ngsi.jsonld>; rel="http://www.w3.org/ns/json-ld#context"; type="application/ld+json"',
	'Accept': 'application/ld+json'
	}

	entities = requests.request("GET",url,headers=headers)

	st.write(entities.json())
	att = entities.json()  

	return att


# Extracts attributes from the GET entities request payload, which will be injected to the ML model 
def extract_attributes(att):
		
	result = dict(
		sepal_length=att['sepal_length'],
		sepal_width=att['sepal_width'],
		petal_length=att['petal_length'],
		petal_width=att['petal_width']
	)

	return result