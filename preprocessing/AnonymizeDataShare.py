from FAPIutils import *
import shutil

##
def main():
    """
    This code is used to anonymize patient data, including the CT volume, lung segmentation mask, and PET SUV volume
    """
    ids = [i for i in range(1, 103)]
    folder_name = 'I:\FAPI\Probanden(SSc)Used'
    save_folder_name = 'I:\FAPI\FAPI_share'
    folders = sorted(list_folder_names(folder_name))
    CT_name = 'CT.nii.gz'
    seg_name = 'lungSeg.nii.gz'
    SUV_name = 'PET_SUVbw.nii.gz'
    for idx in ids:
        print(idx)
        i = idx - 1
        patient_folder = folders[i]
        CT_path = os.path.join(folder_name, patient_folder, 'processed', 'CT.nii.gz')
        seg_path = os.path.join(folder_name, patient_folder, 'processed', 'lungSeg.nii.gz')
        SUV_path = os.path.join(folder_name, patient_folder, 'processed', 'PET_SUVbw.nii.gz')
        new_patient_folder = 'Pat'+str(idx).zfill(3)
        save_folder = os.path.join(save_folder_name, new_patient_folder)
        if not os.path.exists(save_folder):
            os.makedirs(save_folder)

        CT_save_path = os.path.join(save_folder_name, new_patient_folder,  new_patient_folder + '_' + CT_name)
        seg_save_name = os.path.join(save_folder_name, new_patient_folder,  new_patient_folder + '_' + seg_name)
        SUV_save_name = os.path.join(save_folder_name, new_patient_folder, new_patient_folder + '_' + SUV_name)

        shutil.copyfile(CT_path, CT_save_path)
        shutil.copyfile(seg_path, seg_save_name)
        shutil.copyfile(SUV_path, SUV_save_name)

if __name__ == "__main__":
    main()
