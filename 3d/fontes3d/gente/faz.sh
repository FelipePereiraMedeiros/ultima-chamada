#!/bin/bash
# faz.sh nome [vista]: gera e fotografa; andamento em /tmp/nome.log
s=$(date +%s); python3 -u $1.py 2>&1 | grep --line-buffered -v "^Info\|^Fra\|^$\|Saved\|^Bake\|^INFO" > /tmp/$1.log; ./ver.sh "k=$1&v=${2:-f3bcC}&e=1.1" /tmp/$1.png 2100 850 >> /tmp/$1.log 2>&1; echo "fim $(( $(date +%s)-s ))s" >> /tmp/$1.log
