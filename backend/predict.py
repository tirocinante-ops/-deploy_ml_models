import joblib
import numpy as np

# 1. Carica il modello addestrato precedentemente salvato
model = joblib.load('finalized_model.pkl')

# 2. Definisce un campione di test con 5 feature (adeguato al nuovo training)
sample_data = np.array([[5.1, 3.5, 1.4, 0.2, 0.0]])

# 3. Effettua la predizione
prediction = model.predict(sample_data)

# 4. Mostra il risultato
print(f"Campione analizzato: {sample_data.tolist()}")
print(f"Specie predetta dal modello: {prediction[0]}")