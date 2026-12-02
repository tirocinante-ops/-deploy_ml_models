from pathlib import Path
import pandas as pd
import streamlit as st
import requests

from prediction.input_manager import (extract_attributes, get_attributes,
                                      user_input)
from prediction.predict import notify_pred, predict
from processing.data_manager import (column_types, file_upload, load_csv,
                                     save_dataset)
from visualisation.visualisation import plot, plot_notmissing, show_plot

#***************************** Start HTML configuration *****************************

st.set_page_config(page_title ="AI service App",initial_sidebar_state="expanded", layout="wide", page_icon="🌸")

# Configurazione dinamica dell'URL del backend (legge da st.secrets su Streamlit Cloud, fallback su docker locale)
API_URL = st.secrets.get("API_URL", "http://backend:8000")
  
# change the color of button widget
Color = st.get_option("theme.secondaryBackgroundColor")
s = f"""
<style>
div.stButton > button:first-child {{background-color: #fffff ; border: 2px solid {Color}; border-radius:5px 5px 5px 5px; }}
<style>
"""
st.markdown(s, unsafe_allow_html=True)

#************************* End HTML configuration ***************************

def main():
	# Inizializzazione sicura delle variabili di sessione per evitare AttributeError
	if 'file_upload' not in st.session_state:
		st.session_state.file_upload = None
	if 'load_csv' not in st.session_state:
		st.session_state.load_csv = None
	
	st.title("AI service for Iris flower classification powered by FIWARE")
	st.header("Iris species prediction 🌸")
	st.write("This application enables to classify the species of Iris flowers based on their sepal and petal measurements.")
	
	activities = ["About this AI application","Data upload and visualisation","Data preprocessing","Modeling", "Prediction"]
	st.sidebar.title("Navigation")
	choices = st.sidebar.radio("Navigation", activities, label_visibility="collapsed")

	sign = False
	train_X = pd.DataFrame()
	test_X = pd.DataFrame()
	train_Y = pd.DataFrame()
	test_Y = pd.DataFrame()
	accuracy = "Not yet defined before training"
	f1 = "Not yet defined before training"
	duration = "..."


 #************************* Start About this AI application ***************************  

	if choices == 'About this AI application':

		# Ricerca robusta del percorso dell'immagine (funziona sia in locale che su Streamlit Cloud)
		base_dir = Path(__file__).resolve().parent
		possible_paths = [
			base_dir.parent / "storage" / "img2.jpg",
			base_dir / "storage" / "img2.jpg",
			Path("storage/img2.jpg")
		]
		
		image_path = next((p for p in possible_paths if p.exists()), None)
		if image_path:
			st.image(str(image_path))

		st.header("Context")
		st.write("The Iris flower dataset is a classic multivariate dataset introduced by British statistician and biologist Ronald Fisher. It serves as a benchmark for machine learning classification algorithms.")
		st.header("About this application")
		st.write("This application explores features related to Iris flower morphology, modeling, and species prediction using machine learning approaches.")

#********************** End About this AI application *****************----------------


#********************** Start Data upload and visualisation ***************************  
		
	if choices == 'Data upload and visualisation':

		st.subheader('1. Data loading 🏋️')

		st.write("Import your Iris CSV dataset")
		with st.expander("Iris dataset information"):
			st.write("This dataset contains measurements for Iris flowers. The target is to classify the species based on 4 main attributes (sepal length, sepal width, petal length, petal width).")

		
		file = file_upload()
		if file is not None:
			st.session_state.file_upload = file

		if st.session_state.file_upload is not None:
			file = st.session_state.file_upload
			if st.session_state.load_csv is not None:
				df = st.session_state.load_csv
				st.write(file.name + " is loaded") 
			else:
				df = load_csv(file)
				st.session_state.load_csv = df

			# Dataframe columns and types	
			st.write("Columns and their types:")
			df_col = column_types(df)
			st.write(df_col)

			# Show Dataframe 
			st.text("Display uploaded dataframe")
			if st.checkbox("Show dataset"):
				st.dataframe(df)

			st.subheader('2. Data visualisation 👀')
			st.text("Data visualisation")

			plot_types = ("Kernel Density Estimate","Bar")
			
			# User choose type
			chart_type = st.selectbox("Choose your chart type", plot_types)

			with st.container():
				st.subheader(f"Showing:  {chart_type}")
				if chart_type == "Kernel Density Estimate":
					st.write("A kernel density estimate (KDE) plot is a method for visualizing the distribution of the Iris features in the dataset.")
				else: 
					st.write("Distribution of Iris species target class")

			show_plot(df, chart_type)
				
#********************** End Data upload and visualisation ***************************  


#**************************** Start Data preprocessing *******************************

	if choices == 'Data preprocessing':
		st.header("Data preprocessing")
		st.subheader("1. Handling missing values")
		with st.expander("Impact of missing values on ML algorithms"):
			st.write("Training a model with a dataset that has missing values can impact quality. We handle missing values through imputation or filtering.")
		
		if st.session_state.get('file_upload') is not None and st.session_state.get('load_csv') is not None:
			file = st.session_state.file_upload
			df = st.session_state.load_csv
			if 'plot' in st.session_state:
				st.button(label='View missing values distribution')
				fig=st.session_state.plot
				st.pyplot(fig)
			elif st.button(label='View missing values distribution'):
				fig = plot(df)
				st.session_state.plot = fig
	
			dd=df	
			if 'plot_notmissing' in st.session_state:
				st.button(label='Deal with missing values')
				fig2=st.session_state.plot_notmissing
				st.pyplot(fig2)
				sign= True
			elif st.button(label='Deal with missing values'):
				sign= True
				fig2=plot_notmissing(dd)
				st.session_state.plot_notmissing = fig2

			if 'save_dataset' in st.session_state:
				st.button("Save this dataset")
				dd = st.session_state.save_dataset
				st.info("Processed dataset saved!")
			elif st.button(label='Save Dataset') and sign:
				st.spinner("saving..")
				dd = save_dataset(dd,file)
				st.session_state.save_dataset = dd
				st.info("Dataset saved and will be used for training")

		else: 
			st.warning("Please upload file first")

#**************************** End Data preprocessing *******************************
	

#********************************* Start Modeling ***********************************		

	if choices == 'Modeling':
		st.header("Modeling 💡")

		col1, col2 = st.columns((1, 1))

		with col2:

			st.subheader("2. Train Test split")
		
			train_size = st.selectbox("Train size", options=[70,80,90] , index=1)
			test_size = st.selectbox("Test size", options=[30,20,10], index=1)

			if (train_size + test_size != 100):
				st.error("Train and test size sum must be equal to 100")

			if "my_train_test_split" in st.session_state:
				st.success("Dataset splitted!")
			elif st.button(label="Train-test-split"):
				with st.spinner("Split loading.."):
					st.session_state.my_train_test_split = True
				st.success("Dataset splitted!")


		with col1:
			st.subheader("1. Classifier algorithm")

			st.selectbox("Select classification algorithm", options=["RandomForestClassifier"])

			st.info("Link to scikit-learn official documentation about the chosen model [here](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html)")

				
		Col1, Col2 = st.columns((1, 1))

		with Col1:
			st.subheader("3. Model parameters")
			if st.button("Train"):
				try:
					res = requests.post(f"{API_URL}/train", json={"train_size": train_size, "test_size": test_size})
					if res.status_code == 200:
						data = res.json()
						accuracy = data.get("accuracy", "N/A")
						f1 = data.get("f1", "N/A")
						duration = data.get("duration", "N/A")
					else:
						accuracy = "Error"
						f1 = "Error"
				except Exception as e:
					accuracy = "Backend unavailable"
					f1 = "Backend unavailable"


		with Col2:
			st.subheader("4. Model metrics")
			
			st.write("Model accuracy")

			st.warning("Accuracy =  " + str(accuracy) )

			st.write("Model F1 score" )

			st.warning("F1 score =  " + str(f1))

			st.write("Training duration")

			st.warning("Training took =  " + str(duration) + " seconds")

		Column1, Column2 = st.columns((1, 1))

		with Column1:
			st.subheader("5. Saving trained model")
			if st.button("Save model"):
				st.success("model saved")

#******************************* End modeling ******************


#****************************** Start prediction *******************************

	if choices == 'Prediction':
		st.header("Real-time prediction")

		default_id="urn:ngsi-ld:IrisMetrics:<id>"

		st.write("Please provide the id of your request to the Context Broker")
		
		id = user_input(default_id)

		url_entities = f"{API_URL}/get_entities/" + id
			
		if 'get_attributes' in st.session_state:
			st.button(label='Get actual Iris flower parameters')
			att=st.session_state.get_attributes
			att=get_attributes(url_entities)

		elif st.button(label='Get actual Iris flower parameters'):
			att=get_attributes(url_entities)
			st.session_state.get_attributes = att

		result = None
		if 'extract_attributes' in st.session_state:
			st.button(label='Process actual data')
			result= st.session_state.extract_attributes
			st.write("Extracted test sample")
			result = extract_attributes(att)
			st.write(result)
		elif st.button(label='Process actual data'):
			st.write("Extracted test sample")
			result = extract_attributes(att)
			st.write(result)
			st.session_state.extract_attributes = result

		if result is None or any(v is None for v in result.values()):
			st.error("Impossibile procedere: l'entità non esiste nel Context Broker (Entity Not Found) o i dati non sono validi.")
		else:
			if 'predict' in st.session_state:
				st.button(label='Predict')
				response = predict(result)
				notify_pred(id , response[1:-1])
				st.success(response[1:-1])
				if st.button("Notify prediction"):
					notify_pred(id , response[1:-1])
			elif st.button(label='Predict'):
				response = predict(result)
				notify_pred(id , response[1:-1])
				st.session_state.predict = response
				st.success(response[1:-1])
				if st.button("Notify prediction"):
					notify_pred(id , response[1:-1])


if __name__ == '__main__':
	main()