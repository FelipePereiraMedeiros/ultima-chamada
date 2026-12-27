#!/bin/bash
# fazb.sh nome vista res : criatura assada e fotografada; andamento em /tmp/nome.log
s=$(date +%s); RES=${3:-1536} RAPIDO=${4:-0} /home/claude/fer/pesado -x nice -n 5 python3 -u $1.py 2>&1 | grep --line-buffered -v "^Info\|^Fra\|^$\|Saved\|^Bake\|^INFO" > /tmp/$1.log; /home/claude/fer/pesado ./ver.sh "k=$1&v=${2:-f3bpc}&e=1.3" /tmp/arte/$1.png 1900 760 >> /tmp/$1.log 2>&1; echo "fim $(( $(date +%s)-s ))s" >> /tmp/$1.log
