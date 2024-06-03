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

from Libraries.handle_files_to_ignore_V1_0 import   read_from_files_to_ignore, write_lines_to_files_to_ignore, description_of_files_to_ignore
from Libraries.reports_V1_0 import report_on_photos
from Libraries.common_general_functions_V1_4 import *

# #---------------------------------------------------------------------------------------------------------------
# def quit_if_empty(directory='dummy'):
    
    # if not os.listdir(directory):
            # print (  'This directory is empty:', '\n', directory )
            # quit()
    # return    
# #---------------------------------------------------------------------------------------------------------------
# def check_if_dir_exists(directory='dummy'):
 
    # if not os.path.exists(directory):
        # print (  'This directory doesn\'t exist:', '\n', directory )
        # quit ()
    # return
        
# #---------------------------------------------------------------------------------------------------------------   
# def list_files(start_path='.'):
    # file_list = []
    # if not os.listdir(start_path):
            # print( start_path, ":  This directory exists but is empty. Returning a dummy place holder")
            # file_list = ['/dummy_dir/dummy_place_holder.dum']
            # return file_list


    # for root, dirs, files in os.walk(start_path):
        # for file in files:
            # file_list.append(os.path.join(root, file))
    # return file_list
# #---------------------------------------------------------------------------------------------------------------   
# def insert_into_dictionary(full_path_list):
# # Insert files into dictionary
    # full_path_dict=dict()

    # for full_path_name in ( full_path_list ):
        # file_name=os.path.basename(full_path_name)
         
        # counter=0
        # while file_name+';'+str(counter) in  full_path_dict:
            # counter +=1
    
        # full_path_dict[file_name+';'+str(counter)] = full_path_name

    # return full_path_dict

# #---------------------------------------------------------------------------------------------------------------
# def search_in_dictionary (full_path_dict,sd_full_path_name, sd_file_name):
# # First: search for this file in the dictionary. Could be either the central repository or the temp_structure
        # local_counter=0
        # local_key=sd_file_name+';'+str(local_counter)
        # # found_in_repo=False
        # if local_key in  full_path_dict:
           
            # # Explore all ocurrences in repo
            # while local_key in  full_path_dict:
               
                   # # The followind line is superfluous, but this variable is used below, 
                   # # It's done to avoid confusion or maybe adding more if it...        
                   # # Could be changed to repo_file_name=sd_file_name or by using sd_file_name instead.
                   
                                    
                  # repo_file_name=os.path.basename(full_path_dict[local_key])
                  
                  # # Get repo_file_creat_date  and repo_file_size for later use...
                  # repo_file_creat_date, reject_file= get_date_from_file(full_path_dict[local_key], repo_file_name)
                  # repo_file_size=get_file_size(full_path_dict[local_key])
                  
                  # # print (full_path_dict[local_key] , repo_file_creat_date,repo_file_size) 
                  # # print (sd_full_path_name, sd_file_creat_date, sd_file_size )
                  # if sd_file_creat_date == repo_file_creat_date and sd_file_size == repo_file_size:
                      
                      # return True  #  found_in_repo=True
                  # else:
                     # local_counter+=1
                     # local_key=sd_file_name+';'+str(local_counter)
                     # continue
            # return False
                        
        # else:
            # return   False    #  found_in_repo=False          
#---------------------------------------------------------------------------------------------------------------

# def search_in_files_to_ignore( sd_file_name ):
        # found_in_files_to_ignore=False
        # counter_ignore=0 
        # ignore_key=sd_file_name+';'+str(counter_ignore)
        
        # if ignore_key in ignore_files_creat_date_dict:
           
            # while ignore_key in  ignore_files_creat_date_dict:
                # # print( 'Key: ',  ignore_key, 'Size: ', ignore_files_size_dict[ignore_key] , 'SD_size: ' , sd_file_size)
                # # print( 'Key: ',  ignore_key, 'CrD:x', ignore_files_creat_date_dict[ignore_key] , 'xSD_CrD:x' , sd_file_creat_date,'x')
                # if sd_file_creat_date == ignore_files_creat_date_dict[ignore_key] and sd_file_size == ignore_files_size_dict[ignore_key]:
                    # # found_in_files_to_ignore=True
                    
                    # # print ( "Found in ignore:", found_in_files_to_ignore, sd_file_name, ignore_files_size_dict[ignore_key])
                    # return True  # found_in_files_to_ignore= True
                # else:
                    # counter_ignore+=1
                    # ignore_key=sd_file_name+';'+str(counter_ignore)
                    # continue
            # return False   # Searched all ocurrences of this file name but found no match
                                      # # found_in_files_to_ignore= False
        # else:
            # return False    # No such file name is present in the files_to_ignore listing
                                       # # found_in_files_to_ignore= False
    
#---------------------------------------------------------------------------------------------------------------
# MAIN
#---------------------------------------------------------------------------------------------------------------   
global sd_full_dir
global repo_full_path
global temp_struct_path

    
from datetime import datetime

# print (description_of_files_to_ignore.__doc__)    

#---------------------------------------------------------------------------------------------------------------  
# global repo_full_path_dict
repo_full_path_dict=dict()                    # dictionary   key= file_name+';'+hom_count , value= full_path     

# global sd_full_path_list_dict
sd_full_path_list_dict=dict() 

# global temp_struct_full_path_list_dict
temp_struct_full_path_list_dict=dict()

lines_to_add_in_ignore_files=[]

#---------------------------------------------------------------------------------------------------------------
# Define directory names
#---------------------------------------------------------------------------------------------------------------
# SD directory ---------------------------------------------------------------
# sd_full_dir='/samba/public-q/Photos/Test_New/SD_fotos_to_check'
sd_full_dir='/samba/public-q/Photos/2024-03-28_Temp_fotos_Sur'
# sd_full_dir='/samba/public-q/Photos/Test_New/Estr_temp_empty'

# Repository path -------------------------------------------------------
# repo_full_path = '/samba/public-q/Photos/Test_New/Repo'
repo_full_path = '/samba/public-q/Photos/Test_New/empty_dir'
# repo_full_path = '/samba/public-q/Photos/Dir1/2024'

# Temporary structure path-------------------------------------------
# temp_struct_path='/samba/public-q/Photos/Test_New/Estr_temp'
temp_struct_path='/samba/public-q/Photos/2024-03-27_Nuestro_viaje_a_Patagonia'

# Files to ignore --------------------------------------------------------
files_to_ignore_path = "/samba/public-q/Photos/Test_New/files_to_ignore_V1.0.csv"

#---------------------------------------------------------------------------------------------------------------
# Print all the relevant dir and file names:
print ( "SD path:" , sd_full_dir)
print ( "Temp struct path:" , temp_struct_path)
print ( "Repo full path:     ", repo_full_path)
print ( "Files to ignore:     ", files_to_ignore_path)

#---------------------------------------------------------------------------------------------------------------
# Check directories
#---------------------------------------------------------------------------------------------------------------
check_if_dir_exists(sd_full_dir)

quit_if_empty(sd_full_dir)

check_if_dir_exists(repo_full_path)

#---------------------------------------------------------------------------------------------------------------
# Get file list from SD card
#
sd_full_path_list=list_files(sd_full_dir)
print ("Files on SD dir:", len(sd_full_path_list) )

# print (sd_full_path_list)
# quit()
#  
#---------------------------------------------------------------------------------------------------------------
# Get file list from central repository aka repo
#
repo_full_path_list = list_files(repo_full_path)
# print (repo_full_path_list)

# Insert repo files in a dictionary
repo_full_path_dict=insert_into_dictionary(repo_full_path_list)
print ("Repository size is:", len(repo_full_path_dict))
# quit()

#---------------------------------------------------------------------------------------------------------------
# Get file list from temporary structure
temp_struct_full_path_list = list_files(temp_struct_path)
print ("Files in Temp structure:" , len( temp_struct_full_path_list) )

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

report=dict()
report['found_in_ignore']=0
report['added_to_ignore_files']=0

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
            continue
        
        sd_file_size=get_file_size(sd_full_path_name)    
        
        found_in_repo=search_in_dictionary (repo_full_path_dict, sd_full_path_name, sd_file_name, sd_file_creat_date, sd_file_size )
        # print (sd_full_path_name, found_in_repo)
        
        found_in_temp_struct=search_in_dictionary(temp_struct_full_path_list_dict, sd_full_path_name, sd_file_name, sd_file_creat_date, sd_file_size )
        # print ( "Repo:" , found_in_repo, "T_S:", found_in_temp_struct, sd_file_name)
        
        
        # found_in_files_to_ignore=search_in_files_to_ignore(ignore_files_size_dict,  ignore_files_creat_date_dict, sd_full_path_name, sd_file_name)
        found_in_files_to_ignore=search_in_files_to_ignore( ignore_files_creat_date_dict, ignore_files_size_dict, sd_file_name, sd_file_creat_date, sd_file_size )
        # print ( "Found in ignore:", found_in_files_to_ignore, sd_file_name)

        match (found_in_repo, found_in_temp_struct, found_in_files_to_ignore):
            case [False,False,False]:
               report['added_to_ignore_files']+=1
               
               print ( "Repo:",  found_in_repo, "Temp:", found_in_temp_struct, "Ignore:", found_in_files_to_ignore, sd_file_name)
               print("---->Add line to ignore:", sd_file_name, ":", sd_file_size,":", sd_file_creat_date)
               
               line_to_add=sd_file_name+ ':'+ str(sd_file_size) +':'+ sd_file_creat_date
               lines_to_add_in_ignore_files.append(line_to_add)

            case (False, False, True):
               report['found_in_ignore']+=1
               print ( "Repo:",  found_in_repo, "Temp:", found_in_temp_struct, "Ignore:", found_in_files_to_ignore, sd_file_name)
               print("---->In Ignore:", sd_file_name)
    
            case _:
               # print ( "Repo:",  found_in_repo, "Temp:", found_in_temp_struct, "Ignore:", found_in_files_to_ignore, sd_file_name)
               pass
        
        continue  # Not needed but kind of nice for closing the for loop...
        
        # case ( False , True , False )
        # case( False , True , True )
        # case( True , False , False )
        # case( True , False , True )
        # case( True , True , False )
        # case( True , True , True )


# This is the real thing, let's write the lines to files_to_ignore.csv
write_lines_to_files_to_ignore(files_to_ignore_path, lines_to_add_in_ignore_files, sd_full_dir, temp_struct_path, repo_full_path)


# # Get the current date and time
# current_datetime = datetime.now()

# # Format the current date and time as a string
# formatted_datetime = current_datetime.strftime("%Y-%m-%d %H:%M:%S")

# # Print the line with the current date and time
# print("Added by:", sys.argv[0])
# print( "On:", formatted_datetime)
        
# for line in lines_to_add_in_ignore_files: 
    # print (line)

# for key, value in report.items():
     # print ( key, value )

report_on_photos(report)

        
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
