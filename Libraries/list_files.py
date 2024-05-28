#! /usr/bin/python3.12

def list_files(start_path='.'):
    file_list = []
    
    if os.path.exists(start_path):
       if not os.listdir(start_path):
            print( start_path, ":  This directory exists but is empty. Returning a dummy place holder")
            file_list = ['/dummy_dir/dummy_place_holder']
            return file_list
    else:
        print(start_path , "   This directory does not exist.")
        quit ()
    
    for root, dirs, files in os.walk(start_path):
        for file in files:
            file_list.append(os.path.join(root, file))
    return file_list

#---------------------------------------------------------------------------------------------------        
# Here comes the main... only to test this functions
#---------------------------------------------------------------------------------------------------------------

if __name__ == '__main__':
    import sys
    import os


    if len(sys.argv) < 2:
        print ("Provide as an argument a full path to a directory containing files to be listed ")
        quit()
    
    
    file_list=list_files(sys.argv[1])
    for file in file_list:
        print (file)
