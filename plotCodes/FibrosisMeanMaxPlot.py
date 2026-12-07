import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
# Path to the CSV file
csv_file_path = 'output_lung_mean_SUV_Mix2_Multiplier1.2.csv'

# Read the CSV file into a pandas DataFrame
encoding = 'ISO-8859-1'  # or 'ISO-8859-1' or 'cp1252'

# Read the CSV file into a pandas DataFrame with the specified encoding
try:
    df = pd.read_csv(csv_file_path, encoding=encoding)
except UnicodeDecodeError as e:
    print(f"Error reading the CSV file with encoding {encoding}: {e}")
    # Try another encoding or handle the error

# Specify the columns to extract
columns_to_extract = ['mean_SUV_of_normal_lung', 'mean_SUV_of_fibrosis_lung', 'max_SUV_of_fibrosis_lung', 'mean_SUV_of_complete_lung']

# Extract the specified columns
extracted_columns = df[columns_to_extract]
mean_SUV_of_normal_lung = np.array(extracted_columns['mean_SUV_of_normal_lung'])
mean_SUV_of_fibrosis_lung = np.array(extracted_columns['mean_SUV_of_fibrosis_lung'])
max_SUV_of_fibrosis_lung = np.array(extracted_columns['max_SUV_of_fibrosis_lung'])
mean_SUV_of_complete_lung = np.array(extracted_columns['mean_SUV_of_complete_lung'])
X = [x for x in range(0, len(mean_SUV_of_normal_lung))]
# Show the extracted columns

print(extracted_columns)

fig = plt.gcf()
plt.plot(X, mean_SUV_of_complete_lung, marker='.', color='r', label='mean_SUV_of_complete_lung')
plt.plot(X, mean_SUV_of_normal_lung, marker='.', color='k', label='mean_SUV_of_normal_lung')
plt.plot(X, mean_SUV_of_fibrosis_lung, marker='.', color='b', label='mean_SUV_of_fibrosis_lung')
# plt.plot(X, max_SUV_of_fibrosis_lung, marker='.', color='g', label='max_SUV_of_fibrosis_lung')
fig.set_size_inches(6, 4)
plt.ylim([0, 4])
plt.legend(loc="best")

plt.show()
fig.savefig('meanFibrosisSUVs.pdf', dpi=300)

fig = plt.gcf()
plt.plot(X, max_SUV_of_fibrosis_lung, marker='.', color='g', label='max_SUV_of_fibrosis_lung')
plt.legend(loc="best")
plt.show()
fig.savefig('maxFibrosisSUVs.pdf', dpi=300)