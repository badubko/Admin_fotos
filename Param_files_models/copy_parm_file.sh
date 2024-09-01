#! /bin/bash

# Should be executed from this same directory
VERSION="1.0"
if [ "$1" = "" ]
then

      cat <<!FINIS      
      No file to copy provided
      
      cd to the directory which contains all the custom models
      ( usually "Param_files_models" )
      and run this script as:
      ${0} <custom_file>
      and  it will copy and rename it to "../Libraries/define_dirs_V1_4.py"

!FINIS
      exit
fi      
 
# FILE_TO_COPY="../Libraries/""$1"     
FILE_TO_COPY="$1"     

if [ ! -f  "${FILE_TO_COPY}" ] 
then
    echo ${FILE_TO_COPY} "doesn't exist"
    exit
             
fi

TGT_FILE="../Libraries/define_dirs_V1_4.py"


cp -v -i  ${FILE_TO_COPY} ${TGT_FILE}
