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
# Version 1_4 Created as an independent library in order to import it by both main programs
# Version 1_8 updated version number
#---------------------------------------------------------------------------------------------------------------
import shutil
import os
import re
import sys

from Libraries.get_creat_date_and_size_from_file import get_date_from_file , get_file_size 

#---------------------------------------------------------------------------------------------------------------
def quit_if_empty(directory='dummy'):
    
    if not os.listdir(directory):
            print (  'This directory is empty and it shouldn\'t:', '\n', directory )
            quit()
    return    
#---------------------------------------------------------------------------------------------------
def quit_if_dir_not_empty(directory):
    
    if not os.path.exists(directory):
        print (  'This directory doesn\'t exist:', '\n', directory )
        quit()
    else:
        if os.listdir(directory):
            print (  'This directory should be empty but it isn\'t:', '\n', directory )
            quit()
    return
#---------------------------------------------------------------------------------------------------------------
def check_if_dir_exists(directory='dummy'):
 
    if not os.path.exists(directory):
        print (  'This directory doesn\'t exist:', '\n', directory )
        quit ()
    return
        
#---------------------------------------------------------------------------------------------------------------
def get_file_list_from_multiple_repos(repo_list):
    
    file_list = []
    file_count_in_repo=dict()
    
    for each_dir in repo_list:
        file_list_of_repo=list_files(each_dir) 
        file_count_in_repo[each_dir]=len(file_list_of_repo)
        file_list=file_list + file_list_of_repo
    
    return file_list, file_count_in_repo
    
#---------------------------------------------------------------------------------------------------------------
def list_files(directory='.'):
    file_list = []
    
    check_if_dir_exists (directory)
  
    if not os.listdir(directory):
            print( directory, ":  This directory exists but is empty. Returning a dummy place holder")
            file_list.append (directory + '/dummy_place_holder.dum')
            return file_list

    for root, dirs, files in os.walk(directory):
        for each_file in files:
            file_list.append(os.path.join(root, each_file))
    
    return file_list
 
#---------------------------------------------------------------------------------------------------------------  
def insert_into_dictionary(full_path_list):
    # Insert files into dictionary, using the file name as the key,
    # with the extension  converted to lowercase.
    # The full path name is stored "as is"
    
    full_path_dict=dict()

    for full_path_name in ( full_path_list ):
        file_name=os.path.basename(full_path_name)
        name, ext = os.path.splitext(file_name)
        # Convert the extension to lowercase
        ext = ext.lower()
        # Combine the name and the lowercase extension
        file_name = name + ext
         
        counter=0
        while file_name+';'+str(counter) in  full_path_dict:
            counter +=1
    
        full_path_dict[file_name+';'+str(counter)] = full_path_name

    return full_path_dict

#---------------------------------------------------------------------------------------------------------------
def search_in_dictionary (full_path_dict,sd_full_path_name, sd_file_name, sd_file_creat_date, sd_file_size,ignore_resized=True ):
       # First: search for this file in the dictionary. 
       #Could be used either on the central repository or the temp_structure
        
        found_in_repo=False
        resized=False
        local_counter=0
        
        # Convert extension to lower case 
        base, ext = os.path.splitext(sd_file_name) 
        ext = ext.lower()
        sd_file_name=base+ext
        
        local_key=sd_file_name+';'+str(local_counter)
        
        if local_key in  full_path_dict:
           
            # Explore all ocurrences in repo
            while local_key in  full_path_dict :
                       
                  repo_file_name=os.path.basename(full_path_dict[local_key])
                  
                  # Get repo_file_creat_date  and repo_file_size for later use...
                  # In this case, get_ctime_from_dir is always False as we are not reading from the SD card
                  repo_file_creat_date, reject_file= get_date_from_file(full_path_dict[local_key], repo_file_name, False)
                  repo_file_size=get_file_size(full_path_dict[local_key])
                  
                  # print (full_path_dict[local_key] , repo_file_creat_date,repo_file_size) 
                  # print (sd_file_name,  "SD:", sd_file_size , "Repo:",  repo_file_size)
                  if sd_file_creat_date == repo_file_creat_date: 
                    if ignore_resized == False :
                        if sd_file_size == repo_file_size:
                            found_in_repo=True
                            resized= False
                            return found_in_repo, resized     
                        else:
                            found_in_repo=True     #<<<-------
                            resized = True
                            return found_in_repo, resized  
                    else:
                         found_in_repo=True
                         resized= False
                         return found_in_repo, resized     
                        
                  else:
                     local_counter+=1
                     local_key=sd_file_name+';'+str(local_counter)
                     continue
            return found_in_repo, resized # False, False
                        
        else:
            return   found_in_repo, resized    #  found_in_repo=False  , resized= False        
#---------------------------------------------------------------------------------------------------------------

def search_in_files_to_ignore( ignore_files_creat_date_dict, ignore_files_size_dict, sd_file_name, sd_file_creat_date, sd_file_size  ):
        found_in_files_to_ignore=False
        counter_ignore=0 
        
        base, ext = os.path.splitext(sd_file_name) 
        ext = ext.lower()
        sd_file_name=base+ext
                
        ignore_key=sd_file_name+';'+str(counter_ignore)
        
        if ignore_key in ignore_files_creat_date_dict:
           
            while ignore_key in  ignore_files_creat_date_dict:
                # print( 'Key: ',  ignore_key, 'Size: ', ignore_files_size_dict[ignore_key] , 'SD_size: ' , sd_file_size)
                # print( 'Key: ',  ignore_key, 'CrD:x', ignore_files_creat_date_dict[ignore_key] , 'xSD_CrD:x' , sd_file_creat_date,'x')
                
                # Now we ignore the file size, as it should be "file size in SD = file size in files_to_ignore" because
                # when we add this file we take the file size from the SD.
                
                # if sd_file_creat_date == ignore_files_creat_date_dict[ignore_key] and sd_file_size == ignore_files_size_dict[ignore_key]:
                
                if sd_file_creat_date == ignore_files_creat_date_dict[ignore_key] :
                    # found_in_files_to_ignore=True
                    
                    # print ( "Found in ignore:", found_in_files_to_ignore, sd_file_name, ignore_files_size_dict[ignore_key])
                    return True  # found_in_files_to_ignore= True
                else:
                    counter_ignore+=1
                    ignore_key=sd_file_name+';'+str(counter_ignore)
                    continue
            return False   # Searched all ocurrences of this file name but found no match
                                      # found_in_files_to_ignore= False
        else:
            return False    # No such file name is present in the files_to_ignore listing
                                       # found_in_files_to_ignore= False

#---------------------------------------------------------------------------------------------------------------    
def get_deep_size(obj, seen=None):
    """Recursively calculates the size of the object in bytes."""
    size = sys.getsizeof(obj)
    if seen is None:
        seen = set()
    
    obj_id = id(obj)
    if obj_id in seen:
        return 0  # Prevent double-counting
    seen.add(obj_id)

    if isinstance(obj, dict):
        size += sum(get_deep_size(k, seen) + get_deep_size(v, seen) for k, v in obj.items())
    elif isinstance(obj, (list, tuple, set)):
        size += sum(get_deep_size(i, seen) for i in obj)
    
    return size
