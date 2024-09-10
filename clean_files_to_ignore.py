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
import datetime


from Libraries.handle_files_to_ignore_V1_0 import   read_from_files_to_ignore, description_of_files_to_ignore
from Libraries.reports_V1_86 import common_report_defs, report_on_photos
from Libraries.define_dirs_V1_4 import define_dirs
