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
    This is a FAPI quantification code,where the CT lung masks have been processed.
    If you have any questions, feel free to contact Yixing Huang (huangyx@pku.edu.cn)
    :return:
    """


    multiplier = 1.2 #This is a muultiplier to get a dynamic SUV threshold for active fibrosis regions
    #{1.2, 1.5, 2.0}

    #aorta SUV baseline of 102 test patients
    mean_aorta_SUV = [1.22, 1.19, 0.96, 1.21, 1.04, 1.51,
                      0.69, 1.03, 0.82, 0.84, 0.84, 1.08, 1.08, 1.18, 0.97, 0.81,
                      0.88, 1.11, 0.96, 1.17, 1.26, 0.86, 1.27, 1.03, 2.12, 1.15,
                      1.44, 1.52, 1.53, 1.32, 1.27, 1.90, 2.14, 1.01, 3.15, 1.54,
                      2.14, 2.08, 2.09, 1.28, 1.91, 1.88, 1.19, 2.55, 1.85, 1.64,
                      1.02, 1.57, 1.70, 1.42, 2.14, 1.44, 1.15, 1.65, 1.56, 1.82,
                      1.89, 1.54, 1.59, 1.32, 1.47, 2.13, 1.61, 2.29, 1.53, 1.45,
                      1.57, 1.63, 1.55, 1.64, 1.97, 1.83, 1.35, 1.70, 1.01, 0.84,
                      1.35, 1.63, 1.86, 1.81, 1.77, 1.15, 2.34, 1.79, 1.45, 1.34,
                      2.63, 1.76, 1.76, 1.46, 2.27, 1.45, 1.93, 1.46, 1.43, 2.60,
                      2.94, 1.48, 2.59, 1.47, 1.43, 0.55]

    #liver SUV baseline of 102 test patients
    mean_liver_SUV = [0.43, 0.10, 0.58, 0.45, 0.46, 0.75, 0.15, 0.45, 0.37, 0.43,
                      0.41, 0.41, 0.68, 0.46, 0.50, 1.01, 0.67, 0.60, 0.40, 0.59,
                      0.51, 0.35, 0.53, 0.34, 2.87, 0.65, 0.73, 0.73, 0.92, 0.58,
                      0.42, 0.61, 0.77, 0.39, 2.59, 0.81, 2.53, 1.39, 1.24, 0.78,
                      1.03, 0.98, 0.59, 1.18, 0.96, 0.79, 0.59, 0.62, 0.88, 0.85,
                      1.41, 0.61, 0.41, 0.93, 0.89, 1.02, 0.90, 1.30, 0.98, 0.80,
                      1.00, 1.23, 0.60, 0.88, 0.96, 0.88, 0.74, 0.87, 1.42, 0.75,
                      0.90, 0.76, 0.91, 0.71, 0.57, 0.39, 1.18, 0.81, 0.79, 0.57,
                      0.77, 0.60, 1.06, 0.88, 0.55, 0.59, 1.40, 0.68, 0.94, 0.61,
                      0.86, 0.79, 0.88, 0.49, 0.59, 1.25, 1.20, 0.86, 1.90, 0.78,
                      0.77, 0.52]


    folder_name = 'I:/FAPI/New_Patients_June_2024/Rheumatoid Arthritis'
    folders = sorted(list_folder_names(folder_name))
    # print(folders)

    # the quantitative metrics to be saved in the csv file
    fields = ['patient_folder', 'complete_lung_volume_size_in_cm3', 'fibrosis_volume_size_in_cm3', 'ratio=fibrosis/complete_lung',
              'mean_SUV_of_complete_lung', 'mean_SUV_of_normal_lung', 'mean_SUV_of_fibrosis_lung', 'max_SUV_of_fibrosis_lung',
              'baseline_aorta', 'baseline_liver', 'baseline_mix', 'threshold']
    print(fields)
    file = open('FAPI_quantification_June7_Multiplier'+str(multiplier)+'.csv', 'a', newline='')
    writer = csv.writer(file)
    writer.writerow(fields)
    ids = [i for i in range(1, 103)]


    for idx in ids:
        print(idx)
        if idx == 4: ##this patient missing files
            continue
        i = idx - 1
        patient_folder = folders[i]
        CT_folder = get_CT_path(folder_name, patient_folder)
        PET_folder = get_PET_path(folder_name, patient_folder)
        seg_path = get_seg_path(folder_name, patient_folder)
        if seg_path is None or PET_folder is None or CT_folder is None:
            continue
        if idx == 74:  # this patient's CT spacing is incorrect by directly importing the data
            CT_spacing = (0.9765625, 0.9765625, 1.0)
        else:
            CT_volume, CT_spacing, CT_position, CT_direction = get_dicoms_directory(CT_folder)
        baseline_aorta = mean_aorta_SUV[i]

        baseline_liver = mean_liver_SUV[i]

        PET_volume2 = loadFromNifty(folder_name, patient_folder, 'PET_SUVbw.nii.gz')
        if PET_volume2 is None:
            continue
        seg_volume2 = loadFromNifty(folder_name, patient_folder, 'lungSeg.nii.gz')
        # CT_volume = leadFromNifty(folder_name, patient_folder, 'CT.nii.gz')

        suv_mean_lung = getMeanSuvLung(PET_volume2, seg_volume2)
        baseline_mix = (suv_mean_lung + 0.8)/2.0  #This is an empirical formula, which works well for our project
        thresholding = baseline_mix * multiplier
        fibrosis_mask = getFibrosisMask(PET_volume2, seg_volume2, thresholding)
        fibrosis_size_in_voxels = np.sum(fibrosis_mask)
        fibrosis_size_in_cm3 = fibrosis_size_in_voxels * (CT_spacing[0] * CT_spacing[1] * CT_spacing[2]) / 1000
        # print(patient_folder, 'voxel number', fibrosis_size_in_voxels, 'physical volume size in cm3', fibrosis_size_in_cm3)
        fibrosis_volume = np.multiply(fibrosis_mask, PET_volume2)
        # # print('max_SUV_value', np.max(fibrosis_volume), 'mean_SUV_value', np.sum(fibrosis_volume) / fibrosis_size_in_voxels)
        mean_fibrosis = np.sum(fibrosis_volume) / fibrosis_size_in_voxels if fibrosis_size_in_voxels > 0 else 0
        normal_mask = seg_volume2 - fibrosis_mask
        normal_volume = np.multiply(normal_mask, PET_volume2)
        normal_size_in_voxels = np.sum(normal_mask)
        mean_normal = np.sum(normal_volume) / normal_size_in_voxels if normal_size_in_voxels > 0 else 0

        physical_lung_size = np.sum(seg_volume2) * (CT_spacing[0] * CT_spacing[1] * CT_spacing[2]) / 1000

        ratio = fibrosis_size_in_cm3/ physical_lung_size

        row = [patient_folder,  physical_lung_size, fibrosis_size_in_cm3, ratio, suv_mean_lung, mean_normal,
               mean_fibrosis, np.max(fibrosis_volume), baseline_aorta, baseline_liver, baseline_mix, thresholding]
        print(row)
        writer.writerow(row)
        ## save intermediate result files.
        # save2Nifty(PET_volume2, folder_name, patient_folder, 'PET_SUVbw.nii.gz')
        # save2Nifty(seg_volume2, folder_name, patient_folder, 'lungSeg.nii.gz')
        # save2Nifty(CT_volume, folder_name, patient_folder, 'CT.nii.gz')

        # Save the active fibrosis mask, given the dynamic threshold
        save2Nifty(fibrosis_mask, folder_name, patient_folder, 'fibrosis_mask_'+str(multiplier) + '.nii.gz')

        # print('----------------------------------------------')
    file.close()


if __name__ == "__main__":
    main()


