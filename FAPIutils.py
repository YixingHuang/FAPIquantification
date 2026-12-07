import pydicom
import glob
import numpy as np
import math
import nibabel as nib
import pyopencl as cl
from pydicom.data import get_testdata_file
import os
from pydicom.pixel_data_handlers import numpy_handler
from pydicom.pixel_data_handlers.util import apply_modality_lut

"""
untils functions for FAPI quantification defined here.
If you have any questions, feel free to contact Yixing Huang (huangyx@pku.edu.cn)
"""

def list_folder_names(directory):
    folder_names = []
    for entry in os.scandir(directory):
        if entry.is_dir():
            folder_names.append(entry.name)
    return folder_names

def list_file_names(directory):
    folder_names = []
    for entry in os.scandir(directory):
            folder_names.append(entry.name)
    return folder_names


def list_files(directory):
    file_names = []
    for entry in os.scandir(directory):
        if entry.is_file():
            file_names.append(entry.name)
    return file_names


def get_CT_path(folder_name, patient_folder):
    CT_folder_name = 'CT_DATA'
    CT_path = os.path.join(folder_name, patient_folder, CT_folder_name, 'DICOM')
    sub_folders = list_folder_names(CT_path)
    CT_path2 = os.path.join(CT_path, sub_folders[0])
    sub_folders2 = list_folder_names(CT_path2)
    CT_path3 = os.path.join(CT_path2, sub_folders2[0])
    return CT_path3


def get_PET_path(folder_name, patient_folder):
    PET_folder_name = 'PET_DATA'
    PET_path = os.path.join(folder_name, patient_folder, PET_folder_name, 'DICOM')
    if not os.path.exists(PET_path):
        print('No PET folder found in ' + PET_path)
        return None
    sub_folders = list_folder_names(PET_path)
    if len(sub_folders) == 0:
        print('No PET folder found in ' + PET_path)
        return None
    PET_path2 = os.path.join(PET_path, sub_folders[0])
    sub_folders2 = list_folder_names(PET_path2)
    PET_path3 = os.path.join(PET_path2, sub_folders2[0])
    return PET_path3


def get_PET_SUV_path_nii(folder_name, patient_folder):
    PET_SUV_folder_name = 'PET(SUVbw)'
    PET_path = os.path.join(folder_name, patient_folder, PET_SUV_folder_name)
    print(PET_path)
    files = list_files(PET_path)
    if files[0].startswith('.') or files[0][-4:] != '.nii':
        SUV_file = os.path.join(PET_path, files[1])
    else:
        SUV_file = os.path.join(PET_path, files[0])
    return SUV_file


def get_seg_path(folder_name, patient_folder):
    Seg_folder_name = 'Segmentations'
    Seg_path = os.path.join(folder_name, patient_folder, Seg_folder_name)
    sub_folders = list_folder_names(Seg_path)
    if len(sub_folders) == 0:
        if len(list_files(Seg_path)) == 0:
            print('No segmentation folder found in ' + Seg_path)
            Seg_path2 = None
        else:
            Seg_path2 = os.path.join(Seg_path, list_files(Seg_path)[0])
    else:
        Seg_path2 = os.path.join(Seg_path, sub_folders[0])
    return Seg_path2


def read_dicom_file(file_path):
    # get_testdata_file(file_path)
    dicom_file = pydicom.dcmread(file_path)
    return dicom_file

def load_nifty_seg_volume(file_path):
    nifti_img = nib.load(file_path)
    data_volume = nifti_img.get_fdata(dtype=np.float32)
    pixel_spacing = nifti_img.header['pixdim'][1:4]
    # print('pixel spacing', pixel_spacing)
    position = nifti_img.affine[:3, 3]
    # voxel_coordinates = [0, 0, 0]
    # physical_coordinates = nib.affines.apply_affine(nifti_img.affine, voxel_coordinates)

    # print('first_voxel_position', position, physical_coordinates)

    # x_direction_orientation = nifti_img.affine[:3, :3][0, 0]
    # z_direction_orientation = nifti_img.affine[:3, :3][2, 2]
    # if z_direction_orientation > 0:
    #     direction = 1
    # else:
    #     direction = -1
    # directions = [nifti_img.affine[:3, :3][0, 0], nifti_img.affine[:3, :3][1, 1], nifti_img.affine[:3, :3][2, 2]]
    if nifti_img.affine[:3, :3][0, 0] < 0:
        position[0] = - position[0]
        # data_volume = data_volume[::-1, :, :]
    if nifti_img.affine[:3, :3][1, 1] < 0:
        position[1] = - position[1]
        # data_volume = data_volume[:, ::-1, :]
    if nifti_img.affine[:3, :3][2, 2] < 0:
        position[2] = - position[2]
        # data_volume = data_volume[:, :, ::-1]
    direction = 1
    return data_volume, pixel_spacing, position, direction


def get_dicoms_directory(folder_name, suffix='/*', print_header=False, second_folder_name=''):
    seg_files = glob.glob(folder_name + suffix)
    n_files = len(seg_files)
    dicom_file = read_dicom_file(seg_files[0])
    # print(dicom_file)
    dicom_file2 = read_dicom_file(seg_files[1])
    # print(dicom_file2)
    if print_header:
        print(dicom_file)
    position2 = dicom_file2.ImagePositionPatient
    n_Rows = dicom_file.Rows
    n_Columns = dicom_file.Columns
    pixel_spacing = dicom_file.PixelSpacing
    position = dicom_file.ImagePositionPatient
    z_spacing = position2[2] - position[2]
    direction = 1
    if z_spacing < 0:
        dicom_file = read_dicom_file(seg_files[-1])
        position = dicom_file.ImagePositionPatient
        z_spacing = -z_spacing
        direction = -1

    print('direction', direction)
    data_volume = np.zeros([n_Columns, n_Rows, n_files])
    pixel_spacing = (pixel_spacing[0], pixel_spacing[1], z_spacing)

    if os.path.isfile(second_folder_name):
        proxy = nib.load(second_folder_name)
        data_volume = proxy.get_fdata(dtype=np.float32)
        if proxy.affine[:3, :3][2, 2] < 0:
        # if direction < 1:
            data_volume = data_volume[:, :, ::-1]
    else:
        for i in range(n_files):
            seg_file = seg_files[i]
            dicom_file = read_dicom_file(seg_file)
            # if direction < 1:
            #     data_volume[:, :, n_files - 1 -i] = dicom_file.pixel_array.swapaxes(0, 1)
            # else:
            #     data_volume[:, :, i] = dicom_file.pixel_array.swapaxes(0, 1)
            if direction < 1:
                data_volume[:, :, n_files - 1 -i] = numpy_handler.get_pixeldata(dicom_file).reshape(n_Rows,n_Columns).swapaxes(0, 1)
            else:
                data_volume[:, :, i] = numpy_handler.get_pixeldata(dicom_file).reshape(n_Rows,n_Columns).swapaxes(0, 1)

    # print('max value', np.max(data_volume))
    direction = 1
    # if compute_SUV:
    #     save_name = "PET" + "Rackl" + "Ini.nii.gz"
    #     img_nifti = nib.Nifti1Image(data_volume, np.eye(4))
    #     nib.save(img_nifti, save_name)
    #     print(dicom_file[0x0054, 0x0016][0][0x0018, 0x1072].value, dicom_file[0x0008, 0x0031].value)
    #     startTimeSeconds = convertTime2Seconds(dicom_file[0x0054, 0x0016][0][0x0018, 0x1072].value)
    #     scanTimeSeconds = convertTime2Seconds(dicom_file[0x0008, 0x0031].value)
    #     halfTime = float(dicom_file[0x0054, 0x0016][0][0x0018, 0x1075].value)
    #     decayTime = scanTimeSeconds - startTimeSeconds
    #     totalDose = float(dicom_file[0x0054, 0x0016][0][0x0018, 0x1074].value)
    #     decayDose = totalDose * pow(2.0, -(decayTime/halfTime))
    #     weight = float(dicom_file[0x0010, 0x1030].value) * 1000 # convert from kg to g
    #     SUVbwConversionFactor = weight / decayDose
    #
    #     print('HYX', halfTime, decayTime, pow(2.0, -(decayTime/halfTime)), decayDose, weight, SUVbwConversionFactor)
    #     data_volume = np.multiply(data_volume, SUVbwConversionFactor)

    return data_volume, pixel_spacing, position, direction


def get_dicoms_directoryCoding(folder_name, suffix='/*', print_header=False, second_folder_name=''):
    seg_files = glob.glob(folder_name + suffix)
    n_files = len(seg_files)
    dicom_file = read_dicom_file(seg_files[0])
    ds = pydicom.dcmread(seg_files[0])
    print('HYX coding', ds.file_meta.TransferSyntaxUID)
    dicom_file2 = read_dicom_file(seg_files[1])
    # print(dicom_file2)
    if print_header:
        print(dicom_file)
    position2 = dicom_file2.ImagePositionPatient
    n_Rows = dicom_file.Rows
    n_Columns = dicom_file.Columns
    pixel_spacing = dicom_file.PixelSpacing
    position = dicom_file.ImagePositionPatient
    z_spacing = 1.0
    direction = 1
    if z_spacing < 0:
        dicom_file = read_dicom_file(seg_files[-1])
        position = dicom_file.ImagePositionPatient
        z_spacing = -z_spacing
        direction = -1

    print('direction', direction)
    data_volume = np.zeros([n_Columns, n_Rows, n_files])
    pixel_spacing = (pixel_spacing[0], pixel_spacing[1], z_spacing)

    if os.path.isfile(second_folder_name):
        proxy = nib.load(second_folder_name)
        data_volume = proxy.get_fdata(dtype=np.float32)
        if proxy.affine[:3, :3][2, 2] < 0:
        # if direction < 1:
            data_volume = data_volume[:, :, ::-1]
    else:
        for i in range(n_files):
            seg_file = seg_files[i]
            dicom_file = pydicom.dcmread(seg_file, force=True)
            if 'gdcm' in pydicom.config.pixel_data_handlers:
                arr = dicom_file.pixel_array
                arr = apply_modality_lut(arr, dicom_file)
            else:
                print("GDCM handler is not available")
            if direction < 1:
                # data_volume[:, :, n_files - 1 -i] = numpy_handler.get_pixeldata(dicom_file).reshape(n_Rows,n_Columns).swapaxes(0, 1)
                data_volume[:, :, n_files - 1 - i] = arr.reshape(n_Rows, n_Columns).swapaxes(0, 1)
            else:
                # data_volume[:, :, i] = numpy_handler.get_pixeldata(dicom_file).reshape(n_Rows,n_Columns).swapaxes(0, 1)
                data_volume[:, :, i] = arr.reshape(n_Rows, n_Columns).swapaxes(0, 1)

    # print('max value', np.max(data_volume))
    direction = 1
    return data_volume, pixel_spacing, position, direction

def convertTime2Seconds(string_time):
    if '.' in string_time:
        x = string_time.split('.')
        time = x[0]
        residual = float('0.' + x[1])
    else:
        time = string_time
        residual = 0
    length = len(time)
    seconds = int(time[length-2: length])
    minute = int(time[length-4:length-2])
    hour = int(time[length-6:length-4])
    #the date is ignored
    second_time = hour * 3600 + minute * 60 + seconds + residual
    return second_time


def get_shift(seg_position, CT_position, seg_spacing):
    shiftx = int(round((seg_position[0] - CT_position[0]) / seg_spacing[0]))
    shifty = int(round((seg_position[1] - CT_position[1]) / seg_spacing[1]))
    shiftz = int(round((seg_position[2] - CT_position[2]) / seg_spacing[2]))
    return shiftx, shifty, shiftz

def interpolate2D(grid, x, y):
    # Calculate the four surrounding data points in range [0,1]
    x_floor = math.floor(x)
    y_floor = math.floor(y)
    x_floor_plus_one = x_floor + 1
    y_floor_plus_one = y_floor + 1
    x_p = x - x_floor
    y_p = y - y_floor

    # Check boundary conditions
    if x_floor < 0 or x_floor > grid.shape[0] - 1:
        x_floor = None
    if x_floor_plus_one < 0 or x_floor_plus_one > grid.shape[0] - 1:
        x_floor_plus_one = None

    if y_floor < 0 or y_floor > grid.shape[1] - 1:
        y_floor = None
    if y_floor_plus_one < 0 or y_floor_plus_one > grid.shape[1] - 1:
        y_floor_plus_one = None
    # Get function values of the data points and setup function matrix
    a = grid[x_floor, y_floor] if (x_floor is not None and y_floor is not None) else 0.0
    b = grid[x_floor, y_floor_plus_one] if \
        (x_floor is not None and y_floor_plus_one is not None) else 0.0
    c = grid[x_floor_plus_one, y_floor] if \
        (x_floor_plus_one is not None and y_floor is not None) else 0.0
    d = grid[x_floor_plus_one, y_floor_plus_one] if \
        (x_floor_plus_one is not None and y_floor_plus_one is not None) else 0.0

    #                                       [f(0,0) f(0,1)] [1-y]
    # Calculate Interp value with    [1-x x] [f(1,0) f(1,1)] [ y ]
    val_matrix = np.array([[a, b], [c, d]])

    return np.matmul(np.matmul(np.array([1 - x_p, x_p]), val_matrix), np.transpose(np.array([1 - y_p, y_p])))


def read_at_pixel_coordinates(volume, i, j, k):
    k_int = int(math.floor(k))
    k_f = k - k_int
    if k_int < 0 or k_int > volume.shape[2] - 1:
        val_bottom = 0
    else:
        val_bottom = interpolate2D(volume[:,:, k_int], i, j)

    if k_int + 1 < 0 or k_int + 1 > volume.shape[2] - 1:
        val_top = 0
    else:
        val_top = interpolate2D(volume[:,:, k_int + 1], i, j)

    finale_val = val_bottom * (1 - k_f) + val_top * k_f
    return finale_val


def resampling3D(input_volume, input_spacing, input_position, output_shape,
                  output_spacing, output_position):
    output_volume = np.zeros(output_shape)
    for i in range(output_shape[0]):
        for j in range(output_shape[1]):
            for k in range(output_shape[2]):
                wx = output_position[0] + i * output_spacing[0]
                wy = output_position[1] + j * output_spacing[1]
                wz = output_position[2] + k * output_spacing[2]
                i2 = (wx - input_position[0])/input_spacing[0]
                j2 = (wy - input_position[1]) / input_spacing[1]
                k2 = (wz - input_position[2]) / input_spacing[2]
                val = read_at_pixel_coordinates(input_volume, i2, j2, k2)
                output_volume[i, j, k] = val

    return output_volume

def resampling3DOpencl(input_volume, input_spacing, input_position, output_shape,
                  output_spacing, output_position):
    platform = cl.get_platforms()  # get platforms (i.e. GPU/CPU)
    GPU = platform[0].get_devices()  # use the GPU which is in 2nd pos.
    ctx = cl.Context(GPU)  # create context (with GPU)
    queue = cl.CommandQueue(ctx)
    vol_input_openCL = cl.image_from_array(ctx, input_volume.astype(np.float32), 1)
    vol_output = np.zeros(output_shape, dtype=np.float32, order='C')
    # print(vol_output.shape)
    vol_output_openCL = cl.image_from_array(ctx, vol_output, 1, 'w')
    kernel = open("resample.cl").read()  # load .cl file
    prg = cl.Program(ctx, kernel).build()  # Build .cl file
    # print(vol_output_openCL.shape)
    prg.resample3D(queue, vol_output_openCL.shape, None, vol_input_openCL, vol_output_openCL,
                   np.int32(output_shape[0]), np.int32(output_shape[1]), np.int32(output_shape[2]),
                   np.float32(input_spacing[0]), np.float32(input_spacing[1]), np.float32(input_spacing[2]),
                   np.float32(input_position[0]), np.float32(input_position[1]), np.float32(input_position[2]),
                   np.float32(output_spacing[0]), np.float32(output_spacing[1]), np.float32(output_spacing[2]),
                   np.float32(output_position[0]), np.float32(output_position[1]), np.float32(output_position[2]),
               )

    res_np = np.empty_like(vol_output)  # create np array to write in the result

    cl.enqueue_copy(queue, dest=res_np, src=vol_output_openCL, origin=(0,0,0), region=vol_output_openCL.shape)

    return res_np


def getFibrosisMask(input_volume, lung_mask, threshold):
    platform = cl.get_platforms()  # get platforms (i.e. GPU/CPU)
    GPU = platform[0].get_devices()  # use the GPU which is in 2nd pos.
    ctx = cl.Context(GPU)  # create context (with GPU)
    queue = cl.CommandQueue(ctx)
    input_volume = input_volume
    vol_input_openCL = cl.image_from_array(ctx, input_volume.astype(np.float32), 1)
    lung_mask_openCL = cl.image_from_array(ctx, lung_mask.astype(np.float32), 1)
    output_shape = input_volume.shape
    vol_output = np.zeros(input_volume.shape, dtype=np.float32, order='C')
    # print(vol_output.shape)
    vol_output_openCL = cl.image_from_array(ctx, vol_output, 1, 'w')
    kernel = open("resample.cl").read()  # load .cl file
    prg = cl.Program(ctx, kernel).build()  # Build .cl file
    # print(vol_output_openCL.shape)
    prg.getFibrosisMask(queue, vol_output_openCL.shape, None, vol_input_openCL, lung_mask_openCL, vol_output_openCL,
                   np.int32(output_shape[0]), np.int32(output_shape[1]), np.int32(output_shape[2]),
                   np.float32(threshold)
               )

    res_np = np.empty_like(vol_output)  # create np array to write in the result

    cl.enqueue_copy(queue, dest=res_np, src=vol_output_openCL, origin=(0,0,0), region=vol_output_openCL.shape)

    return res_np

def getMeanSuvLung(PETvolume, lungMask):
    PET_lung = np.multiply(PETvolume, lungMask)
    meanSUV = np.sum(PET_lung)/np.sum(lungMask)
    return meanSUV

def save2Nifty(data, folder_name, patient_folder, fileName):
    aff = np.eye(4)
    img_nifti = nib.Nifti1Image(data, aff)
    save_folder = os.path.join(folder_name, patient_folder, 'processed')
    if not os.path.exists(save_folder):
        os.makedirs(save_folder)
    save_name = os.path.join(folder_name, patient_folder, 'processed', fileName)
    nib.save(img_nifti, save_name)

def loadFromNifty(folder_name, patient_folder, fileName):
    save_name = os.path.join(folder_name, patient_folder, 'processed', fileName)
    if not os.path.exists(save_name):
        print('No processed files found in ', patient_folder)
    nifti_img = nib.load(save_name)
    data = nifti_img.get_fdata(dtype=np.float32)
    data = data.copy(order='C')
    return data