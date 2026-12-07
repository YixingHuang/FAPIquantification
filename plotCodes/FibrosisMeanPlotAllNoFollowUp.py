import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
# Path to the CSV file
# multiplier=1.2
# csv_file_path = 'FAPI_quantification_Multiplier' + str(multiplier) + '.csv'
csv_file_path1 = 'FAPI_quantification_June7_Multiplier_1.2.csv'
csv_file_path2 = 'FAPI_quantification_June7_Multiplier_1.5.csv'
csv_file_path3 = 'FAPI_quantification_June7_Multiplier_2.0.csv'
csv_file_path4 = 'output_control_No_ILD.csv'
# Read the CSV file into a pandas DataFrame
encoding = 'ISO-8859-1'  # or 'ISO-8859-1' or 'cp1252'


idx = [i for i in range(102) if i + 1 not in exclude]
# Read the CSV file into a pandas DataFrame with the specified encoding

df1 = pd.read_csv(csv_file_path1, encoding=encoding)
df2 = pd.read_csv(csv_file_path2, encoding=encoding)
df3 = pd.read_csv(csv_file_path3, encoding=encoding)
df4 = pd.read_csv(csv_file_path4, encoding=encoding)
    # Try another encoding or handle the error

# Specify the columns to extract
columns_to_extract = ['mean_SUV_of_normal_lung', 'mean_SUV_of_fibrosis_lung', 'max_SUV_of_fibrosis_lung', 'mean_SUV_of_complete_lung']
columns_to_extract2 = [ 'mean_SUV_of_complete_lung']
# Extract the specified columns
extracted_columns = df1[columns_to_extract]
mean_SUV_of_normal_lung = np.array(extracted_columns['mean_SUV_of_normal_lung'])
mean_SUV_of_fibrosis_lung = np.array(extracted_columns['mean_SUV_of_fibrosis_lung'])
max_SUV_of_fibrosis_lung = np.array(extracted_columns['max_SUV_of_fibrosis_lung'])
mean_SUV_of_complete_lung = np.array(extracted_columns['mean_SUV_of_complete_lung'])

extracted_columns_control = df4[columns_to_extract2]
mean_SUV_of_complete_lung_control = np.array(extracted_columns_control['mean_SUV_of_complete_lung'])
X = [x for x in range(0, len(mean_SUV_of_normal_lung)) if x + 1 not in exclude]
X2 = [x * 3.2 for x in range(0, len(mean_SUV_of_complete_lung_control))]
# Show the extracted columns

extracted_columns2 = df2[columns_to_extract]
mean_SUV_of_normal_lung2 = np.array(extracted_columns2['mean_SUV_of_normal_lung'])
mean_SUV_of_fibrosis_lung2 = np.array(extracted_columns2['mean_SUV_of_fibrosis_lung'])

extracted_columns3 = df3[columns_to_extract]
mean_SUV_of_normal_lung3 = np.array(extracted_columns3['mean_SUV_of_normal_lung'])
mean_SUV_of_fibrosis_lung3 = np.array(extracted_columns3['mean_SUV_of_fibrosis_lung'])

mean_SUV_of_fibrosis_lung = [mean_SUV_of_fibrosis_lung[i] for i in idx]
mean_SUV_of_fibrosis_lung3 = [mean_SUV_of_fibrosis_lung3[i] for i in idx]

mean_SUV_of_complete_lung = [mean_SUV_of_complete_lung[i] for i in idx]
mean_SUV_of_normal_lung = [mean_SUV_of_normal_lung[i] for i in idx]
mean_SUV_of_normal_lung3 = [mean_SUV_of_normal_lung3[i] for i in idx]
X3 = [x for x in range(0, 80)]

fig = plt.gcf()
plt.plot(X2, mean_SUV_of_complete_lung_control, marker='.', color='g', label='mean SUV of complete lung, control group')
# plt.plot(X, mean_SUV_of_complete_lung, marker='.', color='r', label='mean SUV of complete lung')
plt.plot(X3, mean_SUV_of_fibrosis_lung, marker='.', color='k', label='mean SUV of uptake lung, multiplier 1.2')
# plt.plot(X, mean_SUV_of_fibrosis_lung2, marker='+', color='b', label='mean SUV of uptake lung, multiplier 1.5')
plt.plot(X3, mean_SUV_of_fibrosis_lung3, marker='.', color='m', label='mean SUV of uptake lung, multiplier 2.0')

fig.set_size_inches(6, 4)
plt.ylim([0, 4])
plt.legend(loc="best")
# plt.title('mean comparisons for all')
plt.show()
fig.savefig('meanFibrosisSUVsForAllNoFollowUp.pdf', dpi=300)



fig = plt.gcf()
plt.plot(X3, mean_SUV_of_complete_lung, marker='.', color='r', label='mean SUV of complete lung')
plt.plot(X3, mean_SUV_of_normal_lung, marker='.', color='k', label='mean SUV of non-uptake lung, multiplier 1.2')
# plt.plot(X, mean_SUV_of_normal_lung2, marker='+', color='b', label='mean SUV of non-uptake lung, multiplier 1.5')
plt.plot(X3, mean_SUV_of_normal_lung3, marker='.', color='m', label='mean SUV of non-uptake lung, multiplier 2.0')
# plt.plot(X, max_SUV_of_fibrosis_lung, marker='.', color='g', label='max_SUV_of_fibrosis_lung')
fig.set_size_inches(6, 4)
plt.ylim([0, 3])
plt.legend(loc="best")
# plt.title('mean comparisons for all')
plt.show()
fig.savefig('meanNonUptakeSUVsForAllNoFllowUp.pdf', dpi=300)
