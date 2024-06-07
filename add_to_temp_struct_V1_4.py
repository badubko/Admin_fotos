#! /usr/bin/python3.12

# add_to_temp_struct_V1_0

import shutil
import os
import re
import subprocess

from Libraries.handle_files_to_ignore_V1_0 import   read_from_files_to_ignore, description_of_files_to_ignore
from Libraries.reports_V1_0 import report_on_photos
from Libraries.define_dirs_V1_4 import define_dirs

from Libraries.common_general_functions_V1_4 import *

# This variant doesn't use an auxiliary dictionary for counting the homonimous names
# This variant finds the files in the directories 
# This version obtains the creation date either form the file name or from the file itself

# This version of the get_date_from_file is a new one different from ver 11
# This version rejects files on SD cards of 0 size
#  Incorporates a function to copy image file to a temp_structure of pictures 
#  Vers 21 checks in files_to_ignore
#  Vers 22 Now this were commented out  # sd_file_size_dict=dict()  # sd_creat_date_dict=dict() 
#  Because makes no sense to have them as dictionaries.
#  2024/05/06 Renamed to add_to_temp_struct_V1_0
#  2024/06/03 Start adaptation to vers 1.2 by:
#                        importing the dirs form the define_dirs function

#---------------------------------------------------------------------------------------------------
def copy_to_temp_struct(source_path, target_dir_date ):
    
    # Check if the source file exists. We already know it exists!
    # if not os.path.exists(source_path):
        # print("Error: Source file does not exist.")
        # return

    # Construct the target file path
    target_path = os.path.join(temp_struct_path, target_dir_date)
   
     
    # Check if the target directory exists, create if not   
    if not os.path.exists(target_path):
        os.makedirs(target_path)

    try:
        # Get the filename from the source path
        # file_name = os.path.basename(source_path)


        # Copy the file
        shutil.copy2(source_path, target_path)
       
        # print("File copied OK: ", source_path, target_path)

    except Exception as e:
        print("Error:", e)



#---------------------------------------------------------------------------------------------------
#---------------------------------------------------------------------------------------------------        
# MAIN
#---------------------------------------------------------------------------------------------------

#---------------------------------------------------------------------------------------------------------------
# Here comes the main...
#---------------------------------------------------------------------------------------------------------------
if __name__ == '__main__':
    import sys
    print("Python version:", sys.version)
    
repo_full_path_dict=dict()                    # dictionary   file_name+';'+hom_count , full_path

sd_full_path_list=dict() 

report=dict()
report['Found_in_ignore']=0
report['Found_in_repo']=0
report['Added_to_temp_struct']=0     

# This should be checked if exists, its writable and empty
#---------------------------------------------------------------------------------------------------------------


#---------------------------------------------------------------------------------------------------------------
# Get the directory names and files_to_ignore_path
#---------------------------------------------------------------------------------------------------------------

sd_full_dir, repo_full_path, temp_struct_path, files_to_ignore_path=define_dirs()

#---------------------------------------------------------------------------------------------------------------
# Print all the relevant dir and file names:
fmt_str_1 = "{:<17} {}"
print()
print(fmt_str_1.format('SD path:', sd_full_dir))
print(fmt_str_1.format('Temp struct path:', temp_struct_path))
print(fmt_str_1.format('Repo full path:', repo_full_path))
print(fmt_str_1.format('Files to ignore:', files_to_ignore_path))

#---------------------------------------------------------------------------------------------------------------


# This funct will quit if directory is not empty  
quit_if_dir_not_empty(temp_struct_path)

#---------------------------------------------------------------------------------------------------------------
# This will select  files with size >0 and add them to the repository

repo_full_path_list = list_files(repo_full_path)

report['Files in repo']=len(repo_full_path_list)  

# Now insert the repository files in a dictionary using "file_name;N" as the key
# where N is a consecutive numbrer starting from 0 and increasing as homonimous 
# files are found (a cheap way to build a chain of synonyms)

repo_full_path_dict=insert_into_dictionary(repo_full_path_list)

# for full_path_name in ( repo_full_path_list ):
    # file_name=os.path.basename(full_path_name)
    # # print (full_path_name, file_name)
     
    # counter=0
    # while file_name+';'+str(counter) in  repo_full_path_dict:
        # counter +=1
    
    # repo_full_path_dict[file_name+';'+str(counter)] = full_path_name

  
# for fname, path in  repo_full_path_dict.items():
	# print (path, fname )

# print ( "\n" )
#---------------------------------------------------------------------------------------------------------------
# Get the list of files that are to be ignored
# from the files_to_ignore.csv files
#---------------------------------------------------------------------------------------------------------------

ignore_files_size_dict, ignore_files_creat_date_dict =  read_from_files_to_ignore(files_to_ignore_path)

# print ( ignore_files_size_dict)
# print  (ignore_files_creat_date_dict)

# quit()


#---------------------------------------------------------------------------------------------------------------

# Now get the list of files from the SD card to check against the repository

sd_full_path_list=list_files(sd_full_dir)
report['Files on SD dir']=len(sd_full_path_list)

#---------------------------------------------------------------------------------------------------------------

for sd_full_path_name in ( sd_full_path_list ):
        found_in_repo=False
        counter=0
        sd_file_name=os.path.basename( sd_full_path_name)
     
        key=sd_file_name+';'+str(counter)
        # print ( sd_file_name , key)
        # For file in sd card, get creation date as it would be needed in any case
        sd_file_creat_date, reject_file=get_date_from_file(sd_full_path_name,sd_file_name)
        
        # print ('in 1: ', sd_full_path_name , sd_file_creat_date, reject_file,"\n")   
        
        if reject_file== 'True':
            continue
        
        # For file in sd card, get file size, and if zero  skip the file
        sd_file_size=get_file_size(sd_full_path_name)
        
        if sd_file_size == 0:
            print ('in 2: ', sd_full_path_name , sd_file_creat_date, reject_file,sd_file_size, "\n")   
            continue
        #---------------------------------------------------------------------------------------------------------------
        # First: search for this file in the respository
        
        if key in  repo_full_path_dict:
           
            # Explore all ocurrences in repo
            while key in  repo_full_path_dict:
               
                   # The followind line is superfluous, but this variable is used below, 
                   # It's done to avoid confusion or maybe adding more if it...        
                   # Could be changed to repo_file_name=sd_file_name or by using sd_file_name instead.
                   
                                    
                  repo_file_name=os.path.basename(repo_full_path_dict[key])
                  
                  # Save repo_file_creat_date  and repo_file_size_dict for later use...
                  repo_file_creat_date_dict, reject_file= get_date_from_file(repo_full_path_dict[key], repo_file_name)
                  repo_file_size_dict=get_file_size(repo_full_path_dict[key])
                  
                  # print (repo_full_path_dict[key] , repo_file_creat_date,repo_file_size) 
                  
                  if sd_file_creat_date == repo_file_creat_date_dict and sd_file_size == repo_file_size_dict:
                      found_in_repo=True
                      report['Found_in_repo']+=1
                      break
                  else:
                      counter+=1
                      key=sd_file_name+';'+str(counter)
                      continue
        #---------------------------------------------------------------------------------------------------------------
        # Second: search for this file in files_to_ignore
        
        found_in_files_to_ignore=False
        counter_ignore=0 
        key=sd_file_name+';'+str(counter_ignore) 
        
        if key in ignore_files_creat_date_dict:
           
            while key in  ignore_files_creat_date_dict:
                # print( 'Key: ',  key, 'Size: ', ignore_files_size_dict[key] , 'SD_size: ' , sd_file_size)
                # print( 'Key: ',  key, 'CrD:x', ignore_files_creat_date_dict[key] , 'xSD_CrD:x' , sd_file_creat_date,'x')
                if sd_file_creat_date == ignore_files_creat_date_dict[key] and sd_file_size == ignore_files_size_dict[key]:
                    found_in_files_to_ignore=True
                    report['Found_in_ignore']+=1
                    # print( 'Found in ignore: ' , key )
                    break
                else:
                    counter_ignore+=1
                    key=sd_file_name+';'+str(counter_ignore)
                    continue
                    
       
        #---------------------------------------------------------------------------------------------------------------
        if found_in_repo==False and found_in_files_to_ignore== False:
       
                   # print ('Add to temp struct ', key,  sd_file_name, sd_file_creat_date,"\n") 
                   copy_to_temp_struct( sd_full_path_name, sd_file_creat_date)
                   report['Added_to_temp_struct']+=1       
        # else:
                   # if found_in_repo== True:
                      # print ('In repo: ', found_in_repo, 'In ignore: ', found_in_files_to_ignore, key , repo_full_path_dict[key] ,sd_file_name, "\n")  
                   # if    found_in_files_to_ignore == True:
                      # print ('In repo: ', found_in_repo, 'In ignore: ', found_in_files_to_ignore, key , sd_file_name, "\n")  
 
        
report_on_photos(report) 
