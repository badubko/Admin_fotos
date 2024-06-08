#! /usr/bin/python3.12

# -*- coding: utf-8 -*-

# from reports import report_on_photos

def report_on_photos(report_dict):
    fmt_str_1 = "{:<25} {:>6}"
    
    print()
    for key, value in sorted(report_dict.items()):
         print(fmt_str_1.format(key+":", value))
         
    return None
      
