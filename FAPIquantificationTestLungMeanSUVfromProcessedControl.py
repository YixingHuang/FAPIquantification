import pydicom
import glob
import numpy as np
import math
import nibabel as nib
import pyopencl as cl
from pydicom.data import get_testdata_file
import os
from pydicom.pixel_data_handlers import numpy_handler
from FAPIutils import *
import csv

def main():
    """
    this code is to generate quantitative SUC metrics of control patients
    If you have any questions, feel free to contact Yixing Huang (huangyx@pku.edu.cn)
    """

    # aorta SUV baseline of 31 control patients
    mean_aorta_SUV = [0.95, 0.74, 1.09, 1.39, 1.33, 1.10, 0.84, 0.92, 2.19, 1.41,
                  1.39, 1.50, 1.41, 1.15, 1.04, 1.72, 1.48, 1.63, 1.53, 1.45,
                  1.22, 1.36, 1.42, 1.50, 1.91, 1.42, 1.01, 1.47, 2.14, 1.52,
                  1.66]

    #liver SUV baseline of 31 control patients
    mean_liver_SUV = [0.46, 0.35, 0.52, 0.50, 0.57, 1.19, 0.48, 0.33, 0.96, 0.85,
                 0.58, 0.82, 1.05, 1.11, 0.55, 0.71, 0.63, 1.13, 0.84, 0.69,
                 1.04, 0.77, 0.67, 0.67, 1.09, 0.90, 1.49, 1.79, 1.76, 0.73,
                 0.88]

    dcm_suffix = '/*.dcm'

    folder_name = 'I:/FAPI/New_Patients_June_2024/Rheumatoid Arthritis'
    folders = sorted(list_folder_names(folder_name))
    # print(folders)

    fields = ['patient_folder', 'complete_lung_volume_size_in_cm3',
        'mean_SUV_of_complete_lung',  'max_SUV_of_fibrosis_lung',
              'baseline_aorta', 'baseline_liver']
    print(fields)
    file = open('output_control_new_July.csv', 'a', newline='')
    writer = csv.writer(file)
    writer.writerow(fields)

    ids = [i for i in range(1, 32)]

    for idx in ids:
        print(idx)
        if idx == 4:
            continue
        i = idx - 1
        patient_folder = folders[i]
        CT_folder = get_CT_path(folder_name, patient_folder)

        CT_volume, CT_spacing, CT_position, CT_direction = get_dicoms_directory(CT_folder)
        baseline_aorta = mean_aorta_SUV[i]

        baseline_liver = mean_liver_SUV[i]

        PET_volume2 = loadFromNifty(folder_name, patient_folder, 'PET_SUVbw.nii.gz')
        if PET_volume2 is None:
            continue
        seg_volume2 = loadFromNifty(folder_name, patient_folder, 'lungSeg.nii.gz')
        # CT_volume = leadFromNifty(folder_name, patient_folder, 'CT.nii.gz')

        suv_mean_lung = getMeanSuvLung(PET_volume2, seg_volume2)
        PET_lung_region = np.multiply(seg_volume2, PET_volume2)


        physical_lung_size = np.sum(seg_volume2) * (CT_spacing[0] * CT_spacing[1] * CT_spacing[2]) / 1000

        # ratio = fibrosis_size_in_cm3/ physical_lung_size

        row = [patient_folder,  physical_lung_size,  suv_mean_lung,  np.max(PET_lung_region), baseline_aorta, baseline_liver, ]
        print(row)
        writer.writerow(row)


        # print('----------------------------------------------')
    file.close()


if __name__ == "__main__":
    main()


