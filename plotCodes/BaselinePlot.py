import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

"""
This code is used to create a figure/PDF file for the visualization of baseline SUV values of different organs.
"""
# Path to the CSV file
csv_file_path = 'output_lung_mean_SUV_Mix_1.2.csv'

# Read the CSV file into a pandas DataFrame
encoding = 'ISO-8859-1'  # or 'ISO-8859-1' or 'cp1252'

# Read the CSV file into a pandas DataFrame with the specified encoding
try:
    df = pd.read_csv(csv_file_path, encoding=encoding)
except UnicodeDecodeError as e:
    print(f"Error reading the CSV file with encoding {encoding}: {e}")
    # Try another encoding or handle the error

# Specify the columns to extract
## baseline_mix = (suv_mean_lung + 0.8)/2.0, which is an empirical formula
columns_to_extract = ['baseline_aorta', 'baseline_liver', 'baseline_mix', 'mean_SUV_of_complete_lung']

# Extract the specified columns
extracted_columns = df[columns_to_extract]
baseline_aorta_column = np.array(extracted_columns['baseline_aorta'])
baseline_liver = np.array(extracted_columns['baseline_liver'])
baseline_mix = np.array(extracted_columns['baseline_mix'])
mean_SUV_of_complete_lung = np.array(extracted_columns['mean_SUV_of_complete_lung'])
X = [x for x in range(0, len(baseline_aorta_column))]
# Show the extracted columns
print(extracted_columns)

fig = plt.gcf()
plt.plot(X, baseline_aorta_column, marker='.', color='k', label='baseline_aorta')
plt.plot(X, baseline_liver, marker='.', color='b', label='baseline_liver')
plt.plot(X, baseline_mix, marker='.', color='g', label='baseline_mix')
plt.plot(X, mean_SUV_of_complete_lung, marker='.', color='r', label='mean_SUV_of_complete_lung')
fig.set_size_inches(6, 4)
plt.ylim([0, 4])
plt.legend(loc="best")

plt.show()
fig.savefig('baselines.pdf', dpi=300)