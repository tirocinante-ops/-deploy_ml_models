import altair as alt
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
from processing.preprocessing import deal_with_missing_values


# Bar plot with Altair 
def altair_plot(chart_type: str, df):
	""" return altair plots """

	if chart_type == "Bar":
		fig = (
		alt.Chart(df).mark_bar().encode(
		x='species:O',
		y= 'count(species):O',
		color='species:N'
		).interactive()
		)
	
	return fig

# KDE Plot with Seaborn and Matplotlib for Iris Features
def sns_plot(chart_type: str, df):
	if chart_type == "Kernel Density Estimate":
		# Iris species classes: 0, 1, 2
		class_0 = df.query("species == 0")
		class_1 = df.query("species == 1")
		class_2 = df.query("species == 2")
		
		fig, ax = plt.subplots(2, 2, figsize=(10, 8))
		
		# 4 features of Iris dataset mapped onto a 2x2 grid
		features = ["sepal_length", "sepal_width", "petal_length", "petal_width"]
		axes = ax.flatten()
		
		for i, feat in enumerate(features):
			sns.kdeplot(ax=axes[i], x=class_0[feat], label='Class 0 (Setosa)')
			sns.kdeplot(ax=axes[i], x=class_1[feat], label='Class 1 (Versicolor)')
			sns.kdeplot(ax=axes[i], x=class_2[feat], label='Class 2 (Virginica)')
			axes[i].set_title(f"Distribution of {feat}")
			axes[i].legend(loc="upper right")
			
		plt.tight_layout(pad=2)
		st.pyplot(fig)


# Create plots
def show_plot(df, chart_type):
	if chart_type != "Kernel Density Estimate":
		plot = altair_plot(chart_type, df)
		st.altair_chart(plot, use_container_width=True)
	if chart_type == "Kernel Density Estimate":
		sns_plot(chart_type, df)

# Plot of heatmap for missing values of a dataframe 
def plot(df):
	fig = plt.figure()
	plt.title('Missing Values Per Feature')
	nans = df.isna().sum().sort_values(ascending=False).to_frame()
	sns.heatmap(nans, annot=True, vmin=None, fmt='d', cmap='Blues')
	st.pyplot(fig)

	return fig

# Plot dataset after handling missing values
def plot_notmissing(df):
	df = deal_with_missing_values(df)
	fig = plot(df)

	return fig