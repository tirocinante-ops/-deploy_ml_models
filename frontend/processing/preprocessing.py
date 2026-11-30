# Plot dataset after handling missing values -> replaces missing values with the mean of the values in that column corresponding to the same target class (species 0, 1, 2). 
def deal_with_missing_values(df):
	for col in df.columns:
		if col == 'species':
			continue
		for class_val in [0, 1, 2]:
			if 'species' in df.columns:
				missing_indices = df.query(f'species == {class_val}')[col][df[col].isna()].index
				mean_val = df.query(f'species == {class_val}')[col][df[col].notna()].mean()
				df.loc[missing_indices, col] = mean_val
	return df