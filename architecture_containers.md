+-------------------+                                        +---------------------+
|                   |                                        |                     |
|   Streamlit UI    |                                        |  FastAPI Backend    |
|    (Frontend      |                                        |                     |
|    Container)     |                                        | (Backend Container) |
|                   |                                        |                     |    
+---------+---------+                                        +---------+-----------|
          |                                                            |
          | 1. L'utente compila i campi e clicca "Predict"             |
          |    inviando una richiesta POST (con i dati)                |
          +------------------------------------------------------------+
               |
               v
  [ Tunnel Ngrok / Rete Docker Interna ]
               |
               v
  2. Ricezione della richiesta sull'endpoint FastAPI `/predict`
               |
               v
  3. FastAPI valida i dati con Pydantic, carica il modello 
     (`finalized_model.pkl`) dallo storage condiviso e calcola la predizione
               |
               v
  4. (Opzionale) FastAPI registra/aggiorna le metriche o lo stato 
     sul Context Broker FIWARE Orion (`:1026`)
               |
               v
  5. Il backend restituisce il JSON con il risultato della predizione 
     al frontend Streamlit, che lo mostra a schermo all'utente.