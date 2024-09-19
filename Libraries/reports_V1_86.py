#! /usr/bin/python3.12

# -*- coding: utf-8 -*-
# For the next version, it is not needed to use an auxiliary dictionary
# "report_order"
# as the elements of a dictionary are stored in the insert order.

def common_report_defs ():
    import sys
    import re
    import os
    full_prog_name=sys.argv[0]
        
    # Get the full program path and extract only the program name
    prog_name = os.path.basename(sys.argv[0])
        
    # Define regex patterns for matching
    temp_struct_pattern = re.compile(r'add_to_temp_struct')
    ignore_pattern = re.compile(r'add_to_files_to_ignore')
    clean_files_to_ignore_pattern = re.compile(r'clean_files_to_ignore')

    # Use pattern matching (available in Python 3.10 and later)
    match True:
        case _ if temp_struct_pattern.search(prog_name):
            report=dict()
            # add_to_temp_struct
            # Initialize report
            report['Tot_files_in_repos']=0
            report['Tot_files_on_SD_dir']=0
            report['Added_to_temp_struct']=0
            report['Added_to_temp_struct_resized']=0      
            report['Found_in_repo']=0
            report['Found_in_repo_resized']=0
            report['Found_in_ignore']=0
            report['Found_in_both']=0
            report['Rejected_count']=0
           # Initialize report order            
            report_order=dict()
            report_order['Tot_files_in_repos']=1
            report_order['Tot_files_on_SD_dir']=2
            report_order['Found_in_repo']=3
            report_order['Found_in_repo_resized']=4
            report_order['Found_in_ignore']=5
            report_order['Found_in_both']=6
            report_order['Added_to_temp_struct']=7
            report_order['Added_to_temp_struct_resized']=8           
            report_order['Rejected_count']=9
        
        case _ if ignore_pattern.search(prog_name):
            # add_to_files_to_ignore
            # Initialize report
            report=dict()
            report['Tot_files_in_repos']=0
            report['Tot_files_on_SD_dir']=0
            report['Found_in_repos']=0
            report['Found_in_repos_resized']=0
            report['Files in Temp structure']=0
            report['Found_in_ignore']=0
            report['Found_in_temp_struct']=0
            report['in_repo_and_ignore']=0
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
            report_order['in_repo_and_ignore']=8
            report_order['Found_in_all']=9
            report_order['Added_to_ignore_files']=10   
            report_order['Rejected_count']=11
        
        
        case _ if clean_files_to_ignore_pattern.search(prog_name):
            report=dict()
            report['Tot_files_in_repos']=0
            report['Found_in_repos']=0
            report['Total_lines_in_ignore']=0
            report['Total_comment_lines']=0
            report['Added_to_new_ignore']=0
            report['Lines_added_to_log']=0
            report['Invalid_lines_count']=0
        
            report_order=dict()
            report_order['Tot_files_in_repos']=1
            report_order['Found_in_repos']=2
            report_order['Total_lines_in_ignore']=3
            report_order['Total_comment_lines']=4
            report_order['Added_to_new_ignore']=5
            report_order['Lines_added_to_log']=6
            report_order['Invalid_lines_count']=7
        
        case _:
            print("No program name match")
            print("Create a copy of this file renaming it as:")
            print("add_to_temp_struct_fake.py or add_to_files_to_ignore_fake.py")
            quit()
            
    return report, report_order
  

def report_on_photos(report, report_order, file_count_in_repo=None ):
    
    if file_count_in_repo is None :
        # file_count_in_repo = {} 
        # file_count_in_repo['dummy_dir']= 99999
        file_count_in_repo = {"dummy_dir": 9999}

    fmt_str_1 = "{:<35} {:>6}"
    
    print()
    
    for key in file_count_in_repo:
        print ( key, ':  ', file_count_in_repo[key])


# Create a list of tuples (key, value) sorted by the order specified in report_order
# The lambda function extracts the sorting key from the report_order dictionary using the key from each item
    sorted_report = sorted(report.items(), key=lambda item: report_order[item[0] ]  )
    
    # Print each item in the sorted list
    for key, value in sorted_report:
    # for key, value in report.items():   # For the next version w/o the lambda ....
         print(fmt_str_1.format(key+":", value))
      
#---------------------------------------------------------------------------------------------------        
# Here comes the main... only to test this function
#-----------------------------------------------------------------------------------------------------
if __name__ == '__main__':

    import sys
    import re
    import os
    # prog_name=sys.argv[0]
    # print ( prog_name, ":"  )
    
    report=dict()
    report_order=dict()
    report, report_order = common_report_defs()
    
    # full_prog_name=sys.argv[0]
    # print ("full_prog_name:", full_prog_name)
     
    prog_name = os.path.basename(sys.argv[0])
    
    
    temp_struct_pattern = re.compile(r'add_to_temp_struct')
    ignore_pattern = re.compile(r'add_to_files_to_ignore')
    clean_files_to_ignore_pattern = re.compile(r'clean_files_to_ignore')
    match True:
        case _ if temp_struct_pattern.search(prog_name):

            # Add some fake values
            report['Tot_files_in_repos']=11
            report['Tot_files_on_SD_dir']=22
            report['Added_to_temp_struct']=33
            report['Added_to_temp_struct_resized']=44      
            report['Found_in_repo']=55
            report['Found_in_repo_resized']=66
            report['Found_in_ignore']=77
            report['Found_in_both']=88
            report['Rejected_count']=99
    
        case _ if ignore_pattern.search(prog_name):
            # Add some fake values
            report['Tot_files_in_repos']=911
            report['Tot_files_on_SD_dir']=922
            report['Found_in_repos']=933
            report['Found_in_repos_resized']=944
            report['Files in Temp structure']=955
            report['Found_in_ignore']=966
            report['Found_in_temp_struct']=977
            report['in_repo_and_ignore']=988
            report['Found_in_all']=999
            report['Added_to_ignore_files']=91011
            report['Rejected_count']=91012
        
        case _ if clean_files_to_ignore_pattern.search(prog_name):
            report['Tot_files_in_repos']=811
            report['Found_in_repos']=812
            report['Total_lines_in_ignore']=813
            report['Total_comment_lines']=814
            report['Added_to_new_ignore']=815
            report['Lines_added_to_log']=816
            report['Invalid_lines_count']=817
    
    file_count_in_repo=dict()
    file_count_in_repo['dummy_dir1']=98989898
    file_count_in_repo['dummy_dir2']=67676767
    
    
    print( "\nWith defined argument")
    report_on_photos(report, report_order, file_count_in_repo)
    
    print( "\nWith NO argument")
    report_on_photos(report, report_order)
