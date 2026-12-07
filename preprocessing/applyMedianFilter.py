import nibabel as nib
import numpy as np
from scipy.ndimage import median_filter

"""
This code is used to apply median filter 3 times to remove noise in the CT volume;
Denoising as a preprocessing is very useful/necessary for the emi-automatic (automatic + manual) lung segmentation
"""
patient = 'patientID place_holder'
CT_path = 'I:\\FAPI\\New_Patients_June_2024\\Rheumatoid Arthritis\\' + patient +'\\processed\\CT.nii.gz'

nifti_img = nib.load(CT_path)
data = nifti_img.get_fdata(dtype=np.float32)
data = data.copy(order='C')
filtered_volume = median_filter(data, size=3)
filtered_volume = median_filter(filtered_volume, size=3)
filtered_volume = median_filter(filtered_volume, size=3)
aff = np.eye(4)
img_nifti = nib.Nifti1Image(filtered_volume, aff)
nib.save(img_nifti, CT_path2)

