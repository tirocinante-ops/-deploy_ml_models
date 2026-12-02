# Deploy ML Models with Streamlit, FastAPI, Docker, and FIWARE

This project deploys a machine learning model as a REST API backed by FastAPI and a Context Broker (FIWARE Orion), with a Streamlit interface for real-time predictions and management. Services run in Docker containers orchestrated by Docker Compose and can be exposed via Ngrok to cloud frontends.

## Architecture

```mermaid
flowchart LR
    User((User)) -->|HTTPS / UI| Streamlit[Streamlit Frontend / Cloud]
    Streamlit -->|POST /train & /predict<br>via Ngrok Tunnel| API[FastAPI Container<br>:8000]
    API -->|Read / Write| Storage[(Shared Volume /storage)]
    API -->|NGSI-LD REST API| Orion[FIWARE Orion Context Broker<br>:1026]

## Project Structure

```text
deploy_ml_models/
├── backend/
│   ├── main.py              # FastAPI app (endpoints /train, /predict)
│   ├── predict.py           # Logica di predizione
│   ├── finalized_model.pkl  # Modello addestrato salvato
│   ├── Dockerfile           # Immagine Docker del backend
│   └── requirements.txt     # Dipendenze Python del backend
├── frontend/
│   ├── app.py               # Interfaccia Streamlit principale
│   ├── modeling/            # Moduli di modellazione e training UI
│   ├── prediction/          # Logica per le predizioni in tempo reale
│   ├── processing/          # Script di elaborazione dati
│   ├── visualisation/       # Componenti grafici e metriche
│   ├── Dockerfile           # Immagine Docker del frontend
│   └── requirements.txt     # Dipendenze Python del frontend
├── storage/                 # Volume condiviso per i dati (es. dataset Iris)
├── context_data/            # Dati e configurazioni per il contesto FIWARE
├── data-models/             # Modelli dati NGSI-LD
├── docker-compose.yml       # Orchestrazione dei container
├── init_entity.py           # Script di inizializzazione entità Orion
├── Runtime.txt              # Configurazione runtime per il deploy
└── README.md
```

## 🚀 Come avviare tutto (un solo comando)

Da una copia pulita del repository, avvia l'intera infrastruttura (backend, frontend e FIWARE Orion) eseguendo:

```bash
docker compose up --build -d
```

## 🛠️ Passaggi di configurazione e avvio eseguiti

1. Inizializzazione del Dataset e Modello:
Esegui lo script di training per elaborare i dati e generare il modello serializzato all'interno dello storage:

```bash
python train_model.py
```

2. Inizializzazione dell'entità su FIWARE Orion:
Registra l'entità di monitoraggio nel Context Broker eseguendo lo script di inizializzazione:

```bash
python init_entity.py
```

3. Esposizione con Ngrok (per Streamlit Cloud):
Se colleghi un frontend esterno (come Streamlit Cloud) al backend locale, avvia un tunnel Ngrok per puntare alla porta del backend (8000):

```bash
ngrok http 8000
```

4. Copia l'URL pubblico generato da ngrok e incollalo nelle configurazioni/segreti del frontend (es. STREAMLIT_BACKEND_URL).

```bash
API_URL = "<IL_TUO_URL>"
```

### 🔍 Verifica del sistema

1. **Verifica il Backend:** Apri la documentazione interattiva su `http://localhost:8000/docs` per testare gli endpoint `/train`, `/predict` e `/get_entities`.
2. **Verifica il Frontend:** Accedi all'interfaccia Streamlit per eseguire le predizioni in tempo reale e interagire con il modello.

---

## 🔒 Considerazioni sulla produzione (Prima di affidare il servizio a utenti reali)

Prima di esporre questo servizio a utenti reali, è importante implementare:
- **Versionamento del modello:** Tenere traccia delle diverse versioni dei file `.pkl` salvati nello storage.
- **Monitoraggio e log:** Tracciare latenza, errori e richieste di predizione.
- **Autenticazione e autorizzazione:** Proteggere gli endpoint critici (come `/train` e `/predict`).
- **Validazione degli input e rate limiting:** Prevenire abusi sulle API.
- **HTTPS / TLS:** Crittografare tutto il traffico in rete.
- **Gestione sicura delle credenziali:** Evitare di inserire chiavi o token direttamente nel codice.