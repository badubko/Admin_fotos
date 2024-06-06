#! /bin/bash

if [ "$1" = "" ]
then
      echo "No file to copy provided"
      exit
fi      
      
#  FILE_TO_COPY="./Libraries/""$1"     
FILE_TO_COPY="$1"     

if [ ! -f  "${FILE_TO_COPY}" ] 
then
    echo ${FILE_TO_COPY} "doesn't exist"
    exit
             
fi

TGT_FILE="./Libraries/define_dirs_V1_4.py"

# TGT_FILE="./Libraries/kakita.py"

cp -v -i  ${FILE_TO_COPY} ${TGT_FILE}
