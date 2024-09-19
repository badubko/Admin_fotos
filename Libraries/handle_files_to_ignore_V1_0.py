#! /usr/bin/python3.12
# -*- coding: utf-8 -*-
#
#  handle_files_to_ignore.py
#  
#  Copyright 2024 Basilio Dubko <badubko@gmail.com>
#  
#  This program is free software; you can redistribute it and/or modify
#  it under the terms of the GNU General Public License as published by
#  the Free Software Foundation; either version 2 of the License, or
#  (at your option) any later version.
#  
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#  
#  You should have received a copy of the GNU General Public License
#  along with this program; if not, write to the Free Software
#  Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston,
#  MA 02110-1301, USA.
#  
#---------------------------------------------------------------------------------------------------------------
def description_of_files_to_ignore():
    """
    Purpose.
        To keep a record of all files that should be ignored in the subsecuent scans of the SD card 
        
        This is because the user "cleaned" the resulting temporary structure by deleting all the
        unwanted files from it.

    Who writes to it
        This file is generated/updated by the add_to_files_to_ignore.py program
    Who reads/uses it:
        This file is read by the add_to_temp_struct.py program in order to
        ignore all "unwanted" files that are still present on the SD card  and
        thus avoiding to copy them again to the temporary structure.
        
        It is also read by add_to_files_to_ignore to take in account the files that are
        already there before adding more files to the list.
    """
    pass
#---------------------------------------------------------------------------------------------------------------    
#---------------------------------------------------------------------------------------------------------------    
def read_raw_lines_from_files_to_ignore(file_path):
    import os
    raw_lines=()
    
    if not os.path.exists(file_path):
        print("Error: File does not exist.", file_path)
        quit()
      
    try:
        with open(file_path, 'r') as file_to_read:
            lines = file_to_read.readlines()
            
            if not lines:
                print("files_to_ignore is empty:", file_path)
                print("Nothing to clean here...")
                quit()
                
    except Exception as e:
        print("Error:", e)
        
    finally:
        return lines 
    
#---------------------------------------------------------------------------------------------------------------    
import os
def read_from_files_to_ignore(file_path):

    ignore_files_size_dict=dict()
    ignore_files_creat_date_dict=dict()
    
    if not os.path.exists(file_path):
        print("Error: File does not exist.", file_path)
        quit()

    try:
        with open(file_path, 'r') as file_to_read:
            lines = file_to_read.readlines()

            if not lines:
                print("File is empty. Setting default values.")
                file_name="dummy;00"
                ignore_files_size_dict[file_name]=1111
                ignore_files_creat_date_dict[file_name]="2000-01-01"
                # print("FileName: dummy, FileSize: 1000, FileCreationDate: 2000-01-01")
                # print("1- FileName:", file_name, "FileSize:", ignore_files_size_dict[file_name], "FileCreationDate:", ignore_files_creat_date_dict[file_name])
                return ignore_files_size_dict, ignore_files_creat_date_dict

            for line in lines:
                line = line.strip()
                if line.startswith("#"):
                    continue

                fields = line.split(":")
                if len(fields) != 3:
                    # print("Error: Invalid line format. Skipping line:", line)
                    continue
              
                file_name, file_size, file_creation_date = fields
                base, ext = os.path.splitext(file_name) 
                ext = ext.lower()
                file_name=base+ext
                
                counter=0
                while file_name+';'+str(counter) in  ignore_files_creat_date_dict:
                      counter +=1
                 
                key=file_name+';'+str(counter)
                
                ignore_files_size_dict[key]=int(file_size)  # <---- Pay attention to the conversion to int!!!
                
                ignore_files_creat_date_dict[key]=file_creation_date
                
                # print("1- FileName:", key, "FileSize:", ignore_files_size_dict[key], "FileCreationDate:", ignore_files_creat_date_dict[key])
     
    except Exception as e:
        print("Error:", e)

    finally:
       if len(ignore_files_size_dict)== 0 and len(ignore_files_creat_date_dict) == 0:
           file_name="dummy;00"
           ignore_files_size_dict[file_name]=1111
           ignore_files_creat_date_dict[file_name]="2000-01-01"
       return ignore_files_size_dict, ignore_files_creat_date_dict
       
       
#---------------------------------------------------------------------------------------------------------------

def sort_lines_by_first_field(array_of_lines):
    # Define a function to extract the first field from each line
    def get_first_field(line):
        return line.split(":")[0]

    # Generate a sorted copy of the array based on the first field
    sorted_array = sorted(array_of_lines, key=get_first_field)
    return sorted_array
       
#---------------------------------------------------------------------------------------------------------------
def write_lines_to_files_to_ignore(file_path, array_of_lines_to_write, sd_full_dir, temp_struct_path, repos_full_paths=None, sort_lines=True):
     """
    Append lines from array_of_lines to the file specified by file_path.

    Args:
    file_path (str): The path to the file.
    array_of_lines (list): A list containing lines to be appended to the file.

    Returns:
    None
    """
     import sys
     from datetime import datetime
   # Get the current date and time
     current_datetime = datetime.now()

# Format the current date and time as a string
     formatted_datetime = current_datetime.strftime("%Y-%m-%d %H:%M:%S")
     separator='#-------------------------------------------------------------------------------------------------\n'
     fmt_str_1 = "{:<15} {}"
     line1= "# Added by:" +  sys.argv[0]+'\n'       
     line2="# On: " + formatted_datetime+'\n'    
            
     line3="# SD path:                " + sd_full_dir+'\n'   
     line4="# Temp struct path: " + temp_struct_path+'\n'   
     line5="# Repos full paths:      "+'\n'    
     
     try:
        with open(file_path, 'a') as file:
            
            file.write(separator)
            file.write(line1)
            file.write( line2)
            file.write( line3)
            file.write( line4)
            file.write( line5)
            
            for each_repo_name in repos_full_paths:
                 file.write( '#     '+each_repo_name +'\n')
                # print(fmt_str_1.format('  ', each_repo_name))
                        
            file.write(separator)
            
            if len(array_of_lines_to_write) == 0:
                file.write("# No lines were found to write to files_to_ignore...\n")
                return None
            
            if sort_lines == True:
                sorted_array_of_lines_to_write= sort_lines_by_first_field(array_of_lines_to_write)
            else:
                sorted_array_of_lines_to_write=array_of_lines_to_write
            
            for line in sorted_array_of_lines_to_write:
                file.write(line + '\n')
        
    
     except Exception as e:
        print("Error:", e)
        quit()    
     return None        
     
#---------------------------------------------------------------------------------------------------------------
def create_name_for_log (full_path):

    from pathlib import Path
    from datetime import datetime
    current_datetime = datetime.now()
    # formatted_datetime = current_datetime.strftime("%Y%m%d_%H%M%S")
    formatted_datetime = current_datetime.strftime("%Y%m%d")   
    new_name=formatted_datetime+"_cleaned_files_from_ignore.log" 
    
    my_path= Path(full_path).parent
    full_new_path=my_path / new_name

    return full_new_path

#---------------------------------------------------------------------------------------------------------------
def create_name_for_ignore (full_path):

    from pathlib import Path
    from datetime import datetime
    current_datetime = datetime.now()
    # formatted_datetime = current_datetime.strftime("%Y%m%d_%H%M%S")
    formatted_datetime = current_datetime.strftime("%Y%m%d")   
    new_name=formatted_datetime+"_files_to_ignore_clean.csv" 
    
    my_path= Path(full_path).parent
    full_new_path=my_path / new_name

    return full_new_path

# #---------------------------------------------------------------------------------------------------------------
# Here comes the main... only to test this functions
#---------------------------------------------------------------------------------------------------------------
if __name__ == '__main__':
    import sys

# file_path = "/home/badubko/Documents/files_to_ignore.csv"
# file_path = "/home/badubko/Documents/empty.csv"

# ignore_files_size_dict1=dict()
# ignore_files_creat_date_dict1=dict()
#---------------------------------------------------------------------------------------------------------------
# Only to test the functions
    sd_full_dir='/samba/public-q/Photos/Test_New/SD_fotos_to_check'
# sd_full_dir='/samba/public-q/Photos/Test_New/empty_dir'

    repo_full_path = '/samba/public-q/Photos/Test_New/Repo'
# repo_full_path = '/samba/public-q/Photos/Dir1'
    repos_to_search_paths= [ 
                              # "/samba/public-q/Photos/Dir1/2023/2023-01-19_Trenes_Est_Salvador_Maria" ,
                               # "/samba/public-q/Photos/Test_New/empty_dir",
                                # "/kaka/kakita",
                              # "/samba/public-q/Photos/Dir1/2022/2022-01-20_Rio_Manso",
                              
                                 "/samba/public-q/Photos/Dir1", 
                                 "/samba/badubko-q/Photos/Dir0" 
                                ]
    temp_struct_path='/samba/public-q/Photos/Test_New/Estr_temp'

    files_to_ignore_path = "/samba/public-q/Photos/Test_New/files_to_ignore_V1.0.csv"
    
    new_name=create_name_for_log(files_to_ignore_path)
    print (new_name)
    
        
#----------------------------------------------------------------------------------------------------------------
#    print (description_of_files_to_ignore.__doc__)  
    
    if len(sys.argv) < 2:
        print ("Provide a filename.csv as an argument")
        quit()

    
    ignore_files_size_dict1, ignore_files_creat_date_dict1 =  read_from_files_to_ignore(sys.argv[1])

    # print ( ignore_files_size_dict1)
    # print  (ignore_files_creat_date_dict1)

    # for file_name, ignore_files_creat_date in ignore_files_creat_date_dict1.items():
        # print ( file_name, ignore_files_creat_date, ignore_files_size_dict1[file_name])
        
    array_of_lines = ['Line 1', 'Line 2', 'Line 3']
    # array_of_lines = []
    path="/samba/public-q/Photos/Test_New/kaka.csv" 
    
    write_lines_to_files_to_ignore(path,array_of_lines, sd_full_dir , temp_struct_path, repos_to_search_paths)
    
    # write_lines_to_files_to_ignore(path,array_of_lines, sd_full_dir , temp_struct_path, repos_to_search_paths)
