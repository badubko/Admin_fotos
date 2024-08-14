#! /usr/bin/python3.12

# -*- coding: utf-8 -*-
#
#  add_to_ignore_files_V1.0.py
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
#---------------------------------------------------------------------------------------------------------------
# Version 1_0 Shows the lines that will be written to ignore_files register
#---------------------------------------------------------------------------------------------------------------
import shutil
import os
import re
import sys
from datetime import datetime

from Libraries.handle_files_to_ignore_V1_0 import   read_from_files_to_ignore, write_lines_to_files_to_ignore, description_of_files_to_ignore
from Libraries.reports_V1_8 import report_on_photos
from Libraries.common_general_functions_V1_8 import *
from Libraries.define_dirs_V1_4 import define_dirs

#---------------------------------------------------------------------------------------------------------------
# MAIN
#---------------------------------------------------------------------------------------------------------------   
global sd_full_dir
global repo_full_path
global temp_struct_path

    


# print (description_of_files_to_ignore.__doc__)    

#---------------------------------------------------------------------------------------------------------------  
# global repo_full_path_dict
repo_full_path_dict=dict()                    # dictionary   key= file_name+';'+hom_count , value= full_path     

# global sd_full_path_list_dict
sd_full_path_list_dict=dict() 

# global temp_struct_full_path_list_dict
temp_struct_full_path_list_dict=dict()

file_count_in_repo=dict()

lines_to_add_in_ignore_files=[]

report=dict()
report['Tot_files_in_repos']=0
report['Tot_files_on_SD_dir']=0

report['Found_in_repos']=0
report['Found_in_repos_resized']=0
report['Files in Temp structure']=0
report['Found_in_ignore']=0
report['Found_in_temp_struct']=0
report['Found_in_all']=0
report['Added_to_ignore_files']=0
report['Rejected_count']=0


report_order=dict()
report_order['Tot_files_in_repos']=1
report_order['Tot_files_on_SD_dir']=2
report_order['Found_in_repos']=3
report_order['Found_in_repos_resized']=4
report_order['Files in Temp structure']=5
report_order['Found_in_ignore']=6
report_order['Found_in_temp_struct']=7
# report_order['Found_in_both']=8  # Skipped on purpouse: not implemented yet
report_order['Found_in_all']=9
report_order['Added_to_ignore_files']=10   
report_order['Rejected_count']=11

#---------------------------------------------------------------------------------------------------------------
# Get the directory names and files_to_ignore_path
#---------------------------------------------------------------------------------------------------------------

sd_full_dir, repos_to_search_paths , temp_struct_path, files_to_ignore_path=define_dirs()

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

print(fmt_str_1.format('Repos to search paths:', ' ') )
for each_repo_name in repos_to_search_paths:
    print(fmt_str_2.format('  ', each_repo_name))

#---------------------------------------------------------------------------------------------------------------
# Check directories
#---------------------------------------------------------------------------------------------------------------
check_if_dir_exists(sd_full_dir)

quit_if_empty(sd_full_dir)


#---------------------------------------------------------------------------------------------------------------
# Get file list from SD card
#
sd_full_path_list=list_files(sd_full_dir)
report['Tot_files_on_SD_dir']=len(sd_full_path_list)


# print (sd_full_path_list)
# quit()
#  
#---------------------------------------------------------------------------------------------------------------
# Get file list from central repository aka repo
#
repo_full_path_list, file_count_in_repo= get_file_list_from_multiple_repos(repos_to_search_paths)

# print (repo_full_path_list)
report['Tot_files_in_repos']=len(repo_full_path_list) 

# Insert repo files in a dictionary
repo_full_path_dict=insert_into_dictionary(repo_full_path_list)
 
# quit()

#---------------------------------------------------------------------------------------------------------------
# Get file list from temporary structure
check_if_dir_exists(temp_struct_path)

temp_struct_full_path_list = list_files(temp_struct_path)
report['Files in Temp structure']=len(temp_struct_full_path_list) 

#  Insert temp struct files in a dictionary
temp_struct_full_path_list_dict=insert_into_dictionary(temp_struct_full_path_list)

# print (temp_struct_full_path_list_dict)
# quit()
#---------------------------------------------------------------------------------------------------------------
# Get file list from files_to_ignore.csv
# Will get ignore_files_size_dict, ignore_files_creat_date_dict  as dictionaries
# Key is the file name

ignore_files_size_dict, ignore_files_creat_date_dict =  read_from_files_to_ignore(files_to_ignore_path)

# print (ignore_files_creat_date_dict)
# quit()
#---------------------------------------------------------------------------------------------------------------

#---------------------------------------------------------------------------------------------------------------
in_repo=0
in_temp=0
# found_in_ignore=0
# added_to_ignore_files=0
no_action=0


# For each file from SD files list
for sd_full_path_name in ( sd_full_path_list ):
        
        found_in_repo=False
        found_in_temp_struct=False
        found_in_files_to_ignore=False
        
        # counter=0
        sd_file_name=os.path.basename( sd_full_path_name)
     
        # key=sd_file_name+';'+str(counter)
        
        # For file in sd card, get creation date as it would be needed in any case
        sd_file_creat_date, reject_file=get_date_from_file(sd_full_path_name,sd_file_name)
        if reject_file== 'True':
            report['Rejected_count']+=1
            continue
        
        sd_file_size=get_file_size(sd_full_path_name)    
        
        found_in_repo, resized_in_repo =search_in_dictionary (repo_full_path_dict, sd_full_path_name, sd_file_name, sd_file_creat_date, sd_file_size )
        # print (sd_full_path_name, found_in_repo)
        
        # resized is meaningless here, just to comply with the function.
        found_in_temp_struct, resized =search_in_dictionary(temp_struct_full_path_list_dict, sd_full_path_name, sd_file_name, sd_file_creat_date, sd_file_size )
        # print ( "Repo:" , found_in_repo, "T_S:", found_in_temp_struct, sd_file_name)
        
        
        # found_in_files_to_ignore=search_in_files_to_ignore(ignore_files_size_dict,  ignore_files_creat_date_dict, sd_full_path_name, sd_file_name)
        found_in_files_to_ignore=search_in_files_to_ignore( ignore_files_creat_date_dict, ignore_files_size_dict, sd_file_name, sd_file_creat_date, sd_file_size )
        # print ( "Found in ignore:", found_in_files_to_ignore, sd_file_name)

        match (found_in_repo, found_in_temp_struct, found_in_files_to_ignore):
            case [False,False,False]:
               report['Added_to_ignore_files']+=1
               
               # print ( "Repo:",  found_in_repo, "Temp:", found_in_temp_struct, "Ignore:", found_in_files_to_ignore, sd_file_name)
               # print("---->Add line to ignore:", sd_file_name, ":", sd_file_size,":", sd_file_creat_date)
               
               line_to_add=sd_file_name+ ':'+ str(sd_file_size) +':'+ sd_file_creat_date
               lines_to_add_in_ignore_files.append(line_to_add)

            case (True, False, False):
                if resized_in_repo == False:
                    report['Found_in_repos']+=1
                else:
                    report['Found_in_repos_resized']+=1
                    report['Added_to_ignore_files']+=1
                    line_to_add=sd_file_name+ ':'+ str(sd_file_size) +':'+ sd_file_creat_date
                    lines_to_add_in_ignore_files.append(line_to_add)   
            
            case (True, True, False):      #OK
                if resized_in_repo == True:
                    report['Found_in_repos_resized']+=1
                    report['Found_in_temp_struct']+=1
                else:
                    report['Found_in_repos']+=1
                    report['Found_in_temp_struct']+=1
            
            case (False, True, False):   #OK
               report['Found_in_temp_struct']+=1
               
            case (False, False, True):   #OK
               report['Found_in_ignore']+=1
               # print ( "Repo:",  found_in_repo, "Temp:", found_in_temp_struct, "Ignore:", found_in_files_to_ignore, sd_file_name)
               # print("---->In Ignore:", sd_file_name)
                
            case (True, False, False):
                if resized_in_repo == True:
                    report['Found_in_repos_resized']+=1
                    report['Found_in_ignore']+=1
                else:
                     report['Found_in_all']+=1   
                 
                 
            case _:
                report['Found_in_all']+=1
               # print ( "Repo:",  found_in_repo, "Temp:", found_in_temp_struct, "Ignore:", found_in_files_to_ignore, sd_file_name)
               # pass

        continue  # Not needed but kind of nice for closing the for loop...
        
        # case ( False , True , False )
        # case( False , True , True )
        # case( True , False , False )
        # case( True , False , True )
        # case( True , True , False )
        # case( True , True , True )


# This is the real thing, let's write the lines to files_to_ignore.csv
write_lines_to_files_to_ignore(files_to_ignore_path, lines_to_add_in_ignore_files, sd_full_dir, temp_struct_path, repos_to_search_paths)


report_on_photos(report, report_order, file_count_in_repo)

        
quit()
        
# if file
# not Exists in repo 
# not Exists in temp struct
# not Exists in files_to_ignore.csv
# Add a line containing file_name, file_size, file_creation_date to   files_to_ignore_list
#---------------------------------------------------------------------------------------------------------------
# Append to files_to_ignore.csv
# a banner (Containing  dates, etc, etc)
# all lines in files_to_ignore_list 
#---------------------------------------------------------------------------------------------------------------

#---------------------------------------------------------------------------------------------------------------
