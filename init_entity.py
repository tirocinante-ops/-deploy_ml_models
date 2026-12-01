import json
import os
import requests

def create_iris_entity():
    url = "http://localhost:1027/ngsi-ld/v1/entities"
    
    # CORRETTO: usiamo application/ld+json perché il payload contiene @context
    headers = {
        'Content-Type': 'application/ld+json'
    }

    file_path = os.path.join("context_data", "iris_entity.json")

    if not os.path.exists(file_path):
        print(f"❌ File non trovato: {file_path}")
        return

    try:
        with open(file_path, "r") as f:
            payload = json.load(f)

        response = requests.post(url, headers=headers, data=json.dumps(payload))
        
        if response.status_code == 201:
            print("✅ Entità 'urn:ngsi-ld:IrisMetrics:001' creata con successo nel Context Broker!")
        elif response.status_code == 409:
            print("⚠️ L'entità esiste già nel Context Broker.")
        else:
            print(f"❌ Errore nella creazione dell'entità: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"❌ Errore durante la richiesta: {e}")

if __name__ == "__main__":
    create_iris_entity()