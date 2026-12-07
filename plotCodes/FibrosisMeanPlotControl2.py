import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
# Path to the CSV file
# multiplier=1.2
# csv_file_path = 'FAPI_quantification_Multiplier' + str(multiplier) + '.csv'
csv_file_path1 = 'output_control_No_ILD.csv'

# Read the CSV file into a pandas DataFrame
encoding = 'ISO-8859-1'  # or 'ISO-8859-1' or 'cp1252'

# Read the CSV file into a pandas DataFrame with the specified encoding

df1 = pd.read_csv(csv_file_path1, encoding=encoding)

    # Try another encoding or handle the error

# Specify the columns to extract
columns_to_extract = [ 'mean_SUV_of_complete_lung']

# Extract the specified columns
extracted_columns = df1[columns_to_extract]
mean_SUV_of_complete_lung = np.array(extracted_columns['mean_SUV_of_complete_lung'])

X = [x for x in range(0, len(mean_SUV_of_complete_lung))]


fig = plt.gcf()
plt.plot(X, mean_SUV_of_complete_lung, marker='.', color='r', label='mean SUV of complete lung')

fig.set_size_inches(6, 4)
plt.ylim([0, 3])
plt.legend(loc="best")
# plt.title('mean comparisons for all')
plt.show()
fig.savefig('meanFibrosisSUVsForAll.pdf', dpi=300)

fig = plt.gcf()
plt.plot(X, mean_SUV_of_complete_lung, marker='.', color='r', label='mean SUV of complete lung')

fig.set_size_inches(6, 4)
plt.ylim([0, 3])
plt.legend(loc="best")
plt.title('26 patients without ILD')
plt.show()
fig.savefig('26_patients_without_ILD.pdf', dpi=300)
