from pathlib import Path
import pandas as pd
import streamlit as st
from processing.preprocessing import deal_with_missing_values


def get_storage_path():
	# Risale alla cartella principale (root) del progetto partendo da processing/
	base_path = Path(__file__).resolve().parent.parent
	storage_dir = base_path / "storage"
	storage_dir.mkdir(parents=True, exist_ok=True)
	return storage_dir


# Read CSV -> outputs Pandas Dataframe
def load_csv(ds):
	df_input = pd.DataFrame()
	df_input = pd.read_csv(ds) 

	return df_input

# CSV File uploader
def file_upload():
	FILE_TYPES = ["CSV"]
	file = st.file_uploader("Upload file", type=FILE_TYPES)
	show_file = st.empty()
	if not file:
		show_file.info("Please upload a file of type: " + ", ".join(FILE_TYPES))

	return file

# Dataframe columns types 
def column_types(df):
	with st.spinner('Loading data..'):
		df_types = pd.DataFrame(df.dtypes, columns=['Data Type'])

	return df_types.astype(str) 

def save_dataset(df, file):
	new_df = deal_with_missing_values(df)
	
	storage_dir = get_storage_path()
	
	# Pulisce il nome del file evitando doppi prefissi
	filename = file.name
	if filename.startswith("preprocessed_"):
		clean_name = filename
	else:
		clean_name = "preprocessed_" + filename
		
	file_path = storage_dir / clean_name
	new_df.to_csv(file_path, index=False)

	return new_df