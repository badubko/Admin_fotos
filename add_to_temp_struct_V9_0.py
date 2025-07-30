#! /usr/bin/python3.12

# add_to_temp_struct_V1_86
# Version 9_0

import shutil
import os
import re
import subprocess

from Libraries.handle_files_to_ignore_V1_0 import   read_from_files_to_ignore, description_of_files_to_ignore
from Libraries.reports_V9_0 import common_report_defs, report_on_photos
from Libraries.define_dirs_V1_4 import define_dirs
from Libraries.common_general_functions_V9_0 import *

global ignore_resized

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
# 2024/08/01  Version 1.6 will discriminitate files with same creation data and different sizes as "resized"

#---------------------------------------------------------------------------------------------------
def copy_to_temp_struct(source_path, target_dir_date, resized ):
    
    # Check if the source file exists. We already know it exists!
    # if not os.path.exists(source_path):
        # print("Error: Source file does not exist.")
        # return

    # Construct the target file path
    target_path = os.path.join(temp_struct_path, target_dir_date)
   
     
    # Check if the target directory exists, create if not   
    if not os.path.exists(target_path):
        os.makedirs(target_path)
    
    if resized == True:
         target_path = os.path.join( target_path, "Resized" )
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

file_count_in_repo=dict()

#---------------------------------------------------------------------------------------------------------------
# Initialize report counters 
report_1=dict()
report_2=dict()

# No need for this. They will be initialized by the function below.
# Next step: delete all this..

# report['Rejected_count']=0
# report['Added_to_temp_struct']=0   
# report['Added_to_temp_struct_resized']=0
# report['Found_in_repo_resized']=0
# report['Found_in_repo']=0
# report['Found_in_ignore']=0 
# report['Found_in_both']=0 

# Get the initialization of counters for report_1 (main) and report_2 ("the secondary") 
# report_order=dict()
report_1, report_2 = common_report_defs()

# This should be checked if exists, its writable and empty
#---------------------------------------------------------------------------------------------------------------


#---------------------------------------------------------------------------------------------------------------
# Get the directory names and files_to_ignore_path
#---------------------------------------------------------------------------------------------------------------

sd_full_dir, repos_to_search_paths, temp_struct_path, files_to_ignore_path, get_ctime_from_dir, ignore_resized=define_dirs()

if len(repos_to_search_paths) == 0:
    print ('No repos paths defined')
    quit()

#---------------------------------------------------------------------------------------------------------------
# Print all the relevant dir and file names:
fmt_str_1 = "{:<20} {}"
fmt_str_2 = "{:<10} {}"
print()
print(fmt_str_1.format('SD path:', sd_full_dir))
print(fmt_str_1.format('Temp struct path:', temp_struct_path))
print(fmt_str_1.format('Files to ignore:', files_to_ignore_path))
print(fmt_str_1.format('Get create time from dir:', get_ctime_from_dir))
print(fmt_str_1.format('Ignore resized flag:', ignore_resized) )

print(fmt_str_1.format('Repos to search paths:', ' ') )
for each_repo_name in repos_to_search_paths:
    print(fmt_str_2.format('  ', each_repo_name))
#---------------------------------------------------------------------------------------------------------------
# This funct will quit if temporary structure dir is not empty  

quit_if_dir_not_empty(temp_struct_path)

# To add later: if temp struct doesn't exist, then create it

#---------------------------------------------------------------------------------------------------------------
# If SD dir is empty, nothing to do here...
check_if_dir_exists(sd_full_dir)
quit_if_empty(sd_full_dir)

# Get the list of files from the SD card to check against the repository

sd_full_path_list=list_files(sd_full_dir)
report_1['Tot_files_on_SD_dir']=len(sd_full_path_list)

#---------------------------------------------------------------------------------------------------------------

repo_full_path_list, file_count_in_repo= get_file_list_from_multiple_repos(repos_to_search_paths)

report_1['Tot_files_in_repos']=len(repo_full_path_list)  

# Now insert the repository files in a dictionary using "file_name;N" as the key
# where N is a consecutive number starting from 0 and increasing as homonimous 
# files are found (a cheap way to build a chain of synonyms)

# for each_path in repo_full_path_list:
    # print (each_path)


repo_full_path_dict=insert_into_dictionary(repo_full_path_list)

#---------------------------------------------------------------------------------------------------------------
# Get the list of files that are to be ignored
# from the files_to_ignore.csv files
#---------------------------------------------------------------------------------------------------------------

ignore_files_size_dict, ignore_files_creat_date_dict =  read_from_files_to_ignore(files_to_ignore_path)


#---------------------------------------------------------------------------------------------------------------

for sd_full_path_name in ( sd_full_path_list ):
        found_in_repo=False
        found_in_temp_struct=False
        found_in_files_to_ignore=False

#        counter=0
        sd_file_name=os.path.basename( sd_full_path_name)
     
        # For file in sd card, get file size, and if zero  skip the file
        sd_file_size=get_file_size(sd_full_path_name)
        
        if sd_file_size == 0:
            # print ('File size 0; Skipped: ', sd_full_path_name , sd_file_creat_date, reject_file,sd_file_size, "\n")
            print ('File size 0; Skipped: ', sd_full_path_name ,  "\n")
            report_1['Rejected_count']+=1   
            continue


#        key=sd_file_name+';'+str(counter)
        # print ( sd_file_name , key)
        # For file in sd card, get creation date as it would be needed in any case
        sd_file_creat_date, reject_file=get_date_from_file(sd_full_path_name,sd_file_name, get_ctime_from_dir)
        
        # print ('in 1: ', sd_full_path_name , sd_file_creat_date, reject_file,"\n")   
        
        if reject_file== 'True':
            report_1['Rejected_count']+=1
            continue
        

        #---------------------------------------------------------------------------------------------------------------
        # First: search for this file in the repository
        found_in_repo, resized=search_in_dictionary (repo_full_path_dict, sd_full_path_name, sd_file_name, sd_file_creat_date, sd_file_size )
            
        #---------------------------------------------------------------------------------------------------------------
        # Second: search for this file in files_to_ignore

        found_in_files_to_ignore=search_in_files_to_ignore( ignore_files_creat_date_dict, ignore_files_size_dict, sd_file_name, sd_file_creat_date, sd_file_size )           

        #---------------------------------------------------------------------------------------------------------------

        match (found_in_repo, found_in_files_to_ignore):
            case [False,False]:                   
                # print ("Not Found       ", sd_full_path_name, sd_file_creat_date, resized)
                copy_to_temp_struct( sd_full_path_name, sd_file_creat_date, resized)
                report_1['Added_to_temp_struct']+=1       
            
            case [True,False]: 
                # If found in temp struct ( could be resized as possibly the file was rotated and or cropped or modified in some other way...)
                # print ("Found       ", sd_full_path_name, sd_file_creat_date, resized)
                
                report_1['Found_in_repo']+=1
                if resized == True:
                    # copy_to_temp_struct( sd_full_path_name, sd_file_creat_date, resized)
                    # report['Added_to_temp_struct_resized']+=1
                    report_2['Found_in_repo_resized']+=1
            
            case [False,True]: 
                report_1['Found_in_ignore']+=1 
            
            case [True,True]: 
                report_1['Found_in_repo']+=1
                report_2['Found_in_both']+=1 
                # print ('In both:', sd_file_name)
            
            case _:
               # print ( "Repo:",  found_in_repo, "Temp:", found_in_temp_struct, "Ignore:", found_in_files_to_ignore, sd_file_name)
               pass
        
        continue  # Not needed but kind of nice for closing the for loop... 
        
report_on_photos(report_1, report_2, file_count_in_repo) 
