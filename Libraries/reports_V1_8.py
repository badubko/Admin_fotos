#! /usr/bin/python3.12

# -*- coding: utf-8 -*-

# from reports import report_on_photos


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
         print(fmt_str_1.format(key+":", value))
      
#---------------------------------------------------------------------------------------------------        
# Here comes the main... only to test this function
#---------------------------------------------------------------------------------------------------------------
if __name__ == '__main__':
    import sys
    
    report=dict()
    report['Tot_files_in_repo']=11
    report['Tot_files_on_SD_dir']=22
    report['Added_to_temp_struct']=33     
    report['Found_in_repo']=44
    report['Found_in_ignore']=55
    report['Found_in_both']=66
    report['Rejected_count']=77

    report_order=dict()
    report_order['Tot_files_in_repo']=1
    report_order['Tot_files_on_SD_dir']=2
    report_order['Found_in_repo']=3
    report_order['Found_in_ignore']=4
    report_order['Found_in_both']=5
    report_order['Added_to_temp_struct']=6     
    report_order['Rejected_count']=7
    
    file_count_in_repo=dict()
    file_count_in_repo['dummy_dir1']=98989898
    file_count_in_repo['dummy_dir2']=67676767
    
    print( "With defined argument")
    report_on_photos(report, report_order, file_count_in_repo)
    
    print( "With NO argument")
    report_on_photos(report, report_order)
