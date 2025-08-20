#! /usr/bin/python3.12
"""
    A esta funcion le agregamos una mejora para obtener las fechas de creacion
    para los tipos jpg evitando el exiftool y mejorando la performance. (?)
"""
import shutil
import os
import re
import subprocess
from pathlib import Path

from PIL import Image
from PIL.ExifTags import TAGS
from datetime import datetime

def get_date_from_file(full_path_name, file_name, get_ctime_from_dir=False , debug_flag= False ) :
       
    reject_file=False
    if get_ctime_from_dir == True:
    # Get the creation time of the file in seconds since the epoch
        creation_time = os.path.getmtime(full_path_name)
    
    # Convert the creation time to a datetime object
        creation_date = datetime.fromtimestamp(creation_time)
    
    # Format the datetime object as 'YYYY-mm-dd'
        creation_date = creation_date.strftime('%Y-%m-%d')

        return creation_date, reject_file
    
    
    else:
    
        # Define patterns for date formats
        date_patterns = [
            r'(\d{4})[\-_]?(\d{2})[\-_]?(\d{2})',  # YYYY-MM-DD, YYYY_MM_DD, YYYYMMDD
            # r'(\d{4})[\-_]?([01]\d)[\-_]?(\d{2})',  # YYYY-MM-DD, YYYY_MM_DD, YYYYMMDD
            #  r'\b(\d{4})[\-_]?([01]\d)[\-_]?([0-3]\d)\b'  
        ]
        
        
        # Search for date patterns in the file name
        # 
        for pattern in date_patterns:
            match = re.search(pattern, file_name)
            
            if match: # Check if the date makes sense, ie, month is 1 to 12
                year, month, day = match.groups()
                if not (1 <= int(month) <= 12 and 1 <= int(day) <= 31):
                    if debug_flag : print ('No valid date in file name found')
                    continue  # Skip invalid matches and try to get a valid date from the file itself
                
 
                return f"{year}-{month.zfill(2)}-{day.zfill(2)}", reject_file
    
        
        # NO date string found in name, let's see if we can get if from file
        # Define which type of files are going to be analized with exiftool
        
        # Types to be checked later to verify what happens with exiftool
        
        # bmp |  gif | jpg | jpeg | tiff | png  
        # 3gp | avi | mov | qt | mpg| mpeg4| mp4 | wav | wmv | divx | mjpeg
        
        
        # allowed_extensions_only_for_pil= [ '.jpg',  '.jpeg'  ]
        allowed_extensions_only_for_pil= [ '.xxx',  '.yyy'  ]
        
        allowed_extensions= [ '.jpg', '.mov', '.mp4', '.jpeg', '.3gpp' , '.avi' , '.pdf' ]
        
        extension= Path(full_path_name).suffix.lower()
        
        if extension not in allowed_extensions:
                     # File is NOT rejected but no date could be determined from metadada
                     # Only files with len=0 are rejected... But this is performed by other function
            creation_date = '1000-01-01'
            if debug_flag : print ("Got the default date here ", extension)
            return creation_date, reject_file
        
        #---------------------------------------------------------------------------------------------------------------    
        # If get_ctime_from_dir== True -> get time from directory
    
        #---------------------------------------------------------------------------------------------------------------        
        if extension in allowed_extensions_only_for_pil:
            
            date_tags = ['DateTime' ]
            try:
                with Image.open(full_path_name) as img:
                    exif_data = img.getexif()
                    if exif_data:
                        for tag, value in exif_data.items():
                            tag_name = TAGS.get(tag, tag)
                            if tag_name in date_tags:
                                try:
                                    # The date is usually in 'YYYY:MM:DD HH:MM:SS' format
                                    dt = datetime.strptime(value, '%Y:%m:%d %H:%M:%S')
                                    if debug_flag : print ('Date from Pil', dt.strftime('%Y-%m-%d') )
                                    return dt.strftime('%Y-%m-%d') , reject_file
                                except ValueError:
                                    # Handle cases where the date format might be different
                                    continue
                    else:
                        if debug_flag: print ('No date found with PIL')                
            except Exception as e:
                print(f"Error reading EXIF for {full_path_name}: {e}")
        
        try:
            # Try this /usr/bin/exiftool -CreateDate 
            creation_date = subprocess.check_output(
                ['/usr/bin/exiftool', '-q', '-q', '-d', '%Y-%m-%d', '-p', '$DateTimeOriginal', full_path_name]
            ).decode().strip()
            if creation_date:
                return creation_date, reject_file
            else:
                if debug_flag : print('No date found using DateTimeOriginal')    
        except subprocess.CalledProcessError:
                 reject_file= True
    
            # Try getting modify date using exiftool
        try:
                creation_date = subprocess.check_output(
                    ['/usr/bin/exiftool', '-q', '-q', '-d', '%Y-%m-%d', '-p', '$FileModifyDate', full_path_name]
                ).decode().strip()
                if creation_date:
                    return creation_date, reject_file
        except subprocess.CalledProcessError:
                 reject_file= True
             

        creation_date = '1000-01-01'    
        return creation_date, reject_file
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
    
    # check_if_dir_exists (directory)
  
    if not os.listdir(directory):
            print( directory, ":  This directory exists but is empty. Returning a dummy place holder")
            file_list.append (directory + '/dummy_place_holder.dum')
            return file_list

    for root, dirs, files in os.walk(directory):
        for each_file in files:
            file_list.append(os.path.join(root, each_file))
    
    return file_list    
#---------------------------------------------------------------------------------------------------------------    
def get_file_size(full_path_name):
    # Check if the file exists
    if os.path.exists(full_path_name):
        # Get the file size in bytes
       file_size = os.path.getsize(full_path_name)
       return file_size
    else:
        print ( full_path_name)
        print("Something got wrong here: File does not exist.")
        quit ()
#---------------------------------------------------------------------------------------------------        
# Here comes the main... only to test this functions
#---------------------------------------------------------------------------------------------------------------
if __name__ == '__main__':
    
    import sys
    import os
    from pathlib import Path

    
    if len(sys.argv) < 2:
        print ("Provide a full path to a test directory as an argument")
        quit()

    debug_flag = False
    repo_list=[]
    
    test_dir_path_name=sys.argv[1]
    
    # print (test_dir_path_name)

    repo_list.append(test_dir_path_name)
    # 3rd parameter ommited as it will take the default in the function definition
    
    file_list, count = get_file_list_from_multiple_repos( repo_list)
    print ( len(file_list), count )

    
    # print('Test with various methods ')
    
    for sd_full_path_name in file_list:
        # creation_date='992233'
        # file_size=999999
        # reject=False
        sd_file_name=os.path.basename( sd_full_path_name)
        creation_date, reject= get_date_from_file(sd_full_path_name, sd_file_name, get_ctime_from_dir=False , debug_flag= False)
        file_size=get_file_size(sd_full_path_name)
        
        if debug_flag : print (sd_full_path_name,creation_date, file_size,"Reject: ",reject)
        

    

    
    
       
    # print('Test from dir')
    # creation_date, reject= get_date_from_file(full_path_name, file_name, True,True)
    # print (full_path_name,creation_date, "Reject: ", reject)
