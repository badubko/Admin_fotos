#! /bin/bash

# Should be executed from this same directory

if [ "$1" = "" ]
then
      echo "No file to copy provided"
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
