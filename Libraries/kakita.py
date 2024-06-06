#! /usr/bin/python3.12

def define_dirs():

# Define directory names

#---------------------------------------------------------------------------------------------------------------
# SD directory ---------------------------------------------------------------
    sd_full_dir='/samba/public-q/Photos/Test_New/SD_fotos_to_check_original'
# sd_full_dir='/samba/public-q/Photos/Test_New/Estr_temp_empty'
# sd_full_dir='/samba/public-q/Photos/2024-03-28_Temp_fotos_Sur'
# sd_full_dir='/samba/public-q/Copias_Fotos_SD_Cards_y_cels/2024-03-28_Temp_fotos_Sur'

#  sd_full_dir='/samba/public-q/Copias_Fotos_SD_Cards_y_cels/2024-06-03_SD_Basil'

#---------------------------------------------------------------------------------------------------------------
# Repository path -------------------------------------------------------
    repo_full_path = '/samba/public-q/Photos/Test_New/Repo'
# 

# repo_full_path = '/samba/public-q/Photos/Test_New/empty_dir'
# repo_full_path = '/samba/public-q/Photos/Dir1'

#---------------------------------------------------------------------------------------------------------------
# Temporary structure path-------------------------------------------
    temp_struct_path='/samba/public-q/Photos/Test_New/Estr_temp_empty'
    
#    temp_struct_path='/samba/public-q/Temp_Structs/2024-03-27_Nuestro_viaje_a_Patagonia_test'
#    temp_struct_path='/samba/public-q/Temp_Structs/2024-06-03_Temp_Struct_SD_Basil'

#---------------------------------------------------------------------------------------------------------------
# Files to ignore --------------------------------------------------------
    files_to_ignore_path = "/samba/public-q/Photos/Test_Newfiles_to_ignore_test_V1.0.csv"

#---------------------------------------------------------------------------------------------------------------
    return sd_full_dir, repo_full_path, temp_struct_path, files_to_ignore_path
