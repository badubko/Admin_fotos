#! /usr/bin/python3.12

# -*- coding: utf-8 -*-

# from reports import report_on_photos
report_order=dict()
report_order['Found_in_ignore',4]=0
report_order['Found_in_repo',3]=0
report_order['Added_to_temp_struct',6]=0     
report_order['Rejected_count',7]=0
report_order['Found_in_both',5]=0
report_order['Tot_files_on_SD_dir',2]=0
report_order['Tot_files_in_repo',1]=0

def report_on_photos(report_dict):
    fmt_str_1 = "{:<25} {:>6}"
    
    print()
    for key, value in sorted(report_dict.items()):
         print(fmt_str_1.format(key+":", value))
         
    return None
      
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

    report_on_photos(report)
    

