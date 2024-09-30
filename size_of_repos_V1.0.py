#! /usr/bin/python3.12

# -*- coding: utf-8 -*-
#
#  clean_files_to_ignore.py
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
import shutil
import os
import re
import sys
from datetime import datetime


from Libraries.handle_files_to_ignore_V1_0 import   *
from Libraries.reports_V1_86 import common_report_defs, report_on_photos
from Libraries.common_general_functions_V1_8 import *
from Libraries.define_dirs_V1_4 import define_dirs

#---------------------------------------------------------------------------------------------------------------
def description_of_clean_files_to_ignore():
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
# Here comes the main...
#---------------------------------------------------------------------------------------------------------------
if __name__ == '__main__':
    import sys
    # print("Python version:", sys.version)
    
repo_full_path_dict=dict()                    # dictionary   file_name+';'+hom_count , full_path
file_count_in_repo=dict()

#---------------------------------------------------------------------------------------------------------------

#---------------------------------------------------------------------------------------------------------------
# Get the needed directory paths 
# In this program, only repos_to_search_paths  and files_to_ignore_path are relevant.
# The other defs are kept only to reuse the config file
sd_full_dir, repos_to_search_paths, temp_struct_path, files_to_ignore_path, get_ctime_from_dir=define_dirs()

if len(repos_to_search_paths) == 0:
    print ('No repos paths defined')
    quit()

#---------------------------------------------------------------------------------------------------------------
#---------------------------------------------------------------------------------------------------------------
# Print all the relevant dir and file names:
fmt_str_1 = "{:<20} {}"
fmt_str_2 = "{:<10} {}"
print()

print(fmt_str_1.format('Files to ignore:', files_to_ignore_path))
print(fmt_str_1.format('Get create time from dir:', get_ctime_from_dir))

print(fmt_str_1.format('Repos to search paths:', ' ') )
for each_repo_name in repos_to_search_paths:
    print(fmt_str_2.format('  ', each_repo_name))
    
#---------------------------------------------------------------------------------------------------------------
# Get file list from central repository aka repo
#
report=dict()
repo_full_path_list, file_count_in_repo= get_file_list_from_multiple_repos(repos_to_search_paths)

report['Tot_files_in_repos']=len(repo_full_path_list)  

# Now insert the repository files in a dictionary using "file_name;N" as the key
# where N is a consecutive number starting from 0 and increasing as homonimous 
# files are found (a cheap way to build a chain of synonyms)

# for each_path in repo_full_path_list:
    # print (each_path)


repo_full_path_dict=insert_into_dictionary(repo_full_path_list)    

repo_tot_size_bytes = get_deep_size(repo_full_path_dict)

print ("Total size of repository dict:", repo_tot_size_bytes," bytes")

len_of_keys=0
len_of_data=0

for key, data in repo_full_path_dict.items():
    len_of_keys+=len(key)
    len_of_data+=len(data)

mt_str_1 = "{:<15} {:>12}"    
print(fmt_str_1.format("Len of Keys:", len_of_keys))
print(fmt_str_1.format("Len of Data:", len_of_data))    
print(fmt_str_1.format("Total len:", len_of_keys+len_of_data))    
quit()

#---------------------------------------------------------------------------------------------------------------
# Now read all the lines in files to ignore.
# 
raw_lines=read_raw_lines_from_files_to_ignore(files_to_ignore_path)
report['Total_lines_in_ignore']= len(raw_lines)

# ignore_tot_size_bytes=get_deep_size(raw_lines)
# print ("Total size of ignore:", ignore_tot_size_bytes," bytes")


# tot_lines=0

# for each_line in raw_lines:
    # tot_lines+=1
    # print ( each_line )
    
# print ('Total Lines in ignore:', len(raw_lines), tot_lines )

lines_to_write_to_log=[]
lines_to_write_to_new_files_to_ignore=[]

for each_line in raw_lines:

    found_in_repo=False
    
    line = each_line.strip()
    # Comment lines should be kept "as is" and written directly to the "clean version" of files_to_ignore 
    if line.startswith("#"):
            lines_to_write_to_new_files_to_ignore.append(line)
            report['Total_comment_lines']+=1
            report['Added_to_new_ignore']+=1
            continue
        
    else:
            fields = line.split(":")
            if len(fields) != 3:
                report['Invalid_lines_count']+=1
                    # print("Error: Invalid line format. Skipping line:", line)
                continue
              
            file_name, file_size, file_creation_date = fields
            base, ext = os.path.splitext(file_name) 
            ext = ext.lower()
            file_name=base+ext
            file_size_int=int(file_size)
            
            # Check if file is present in the repositories
            # If found the line containing it should not be in files_to_ignore, so write it to the log file
            # If not found, that's OK so the line should be copied to the "clean version" 
            found_in_repo, resized_in_repo = search_in_dictionary (repo_full_path_dict,None, file_name, file_creation_date, file_size_int )
            if  found_in_repo == True:
                lines_to_write_to_log.append(line)
                report['Found_in_repos']+=1
                report['Lines_added_to_log']+=1
            else:
                lines_to_write_to_new_files_to_ignore.append(line)
                report['Added_to_new_ignore']+=1
                

new_name_for_log=create_name_for_log(files_to_ignore_path)
write_lines_to_files_to_ignore(new_name_for_log, lines_to_write_to_log, 'Ignored', 'Ignored', repos_to_search_paths, False)

new_name_for_ignore= create_name_for_ignore(files_to_ignore_path)
write_lines_to_files_to_ignore(new_name_for_ignore, lines_to_write_to_new_files_to_ignore, 'Ignored', 'Ignored', repos_to_search_paths, False)

report_on_photos(report, report_order, file_count_in_repo)
