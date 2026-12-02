from pathlib import Path
import time

import joblib
import numpy as np
import pandas as pd
from sklearn import model_selection
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score


def get_data_path():
	# Cerca prima nel volume Docker montato in /storage, altrimenti usa il percorso assoluto dalla root
	storage_dir = Path("/storage")
	if not storage_dir.exists():
		storage_dir = Path(__file__).resolve().parent.parent.parent / "storage"
	
	# Cerca qualsiasi file CSV preprocessato esistente per evitare problemi con i nomi
	files = list(storage_dir.glob("preprocessed_*.csv"))
	if files:
		return files[0]
		
	return storage_dir / "preprocessed_iris.csv"


# train test split function: gets input from user selection of test and train size from the UI 
def my_train_test_split(train_size, test_size):
	csv_path = get_data_path()
	if not csv_path.exists():
		raise FileNotFoundError(f"Dataset non trovato in {csv_path}. Salva prima il dataset dalla sezione 'Data preprocessing' dell'app!")
	
	data = pd.read_csv(csv_path)
	train_x, test_x, train_y, test_y = model_selection.train_test_split(
		data.iloc[:, :-1], data.iloc[:, -1], test_size=test_size, train_size=train_size, random_state=42)
	
	return train_x, test_x, train_y, test_y	

def training(model, test_size, train_size):
	csv_path = get_data_path()
	if not csv_path.exists():
		raise FileNotFoundError(f"Dataset non trovato in {csv_path}. Salva prima il dataset dalla sezione 'Data preprocessing' dell'app!")
	
	data = pd.read_csv(csv_path)
	train_x, test_x, train_y, test_y = model_selection.train_test_split(
		data.iloc[:, :-1], data.iloc[:, -1], test_size=test_size, train_size=train_size, random_state=42)
	
	t0 = time.time()
	trained_model = model.fit(train_x, train_y)
	duration = time.time() - t0
	duration = np.round(duration, 3)
	y_test_pred = trained_model.predict(test_x)

	test_accuracy = np.round(accuracy_score(test_y, y_test_pred), 3)
	test_f1 = np.round(f1_score(test_y, y_test_pred, average="weighted"), 3)
	acc = trained_model.score(test_x, test_y)

	# Salva il modello addestrato nella cartella backend corretta alla root del progetto
	base_path = Path(__file__).resolve().parent.parent.parent
	model_path = base_path / "backend" / "finalized_model.pkl"
	joblib.dump(trained_model, model_path)

	return test_accuracy, test_f1, duration


if __name__ == "__main__":
	# Esecuzione di prova da terminale per generare il file pkl
	print("Avvio training di default...")
	clf = RandomForestClassifier(random_state=42)
	acc, f1, dur = training(clf, test_size=0.2, train_size=0.8)
	print(f"Training completato! Accuracy: {acc}, F1: {f1}, Durata: {dur}s")
	print("File 'finalized_model.pkl' salvato con successo in backend/")