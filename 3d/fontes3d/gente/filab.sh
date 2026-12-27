#!/bin/bash
# fila de criaturas: uma linha "nome resolucao" em /tmp/filab; assa e fotografa sem segurar a fila
while :; do l=$(head -1 /tmp/filab 2>/dev/null); if [ -z "$l" ]; then sleep 3; continue; fi; [ "$l" = fim ] && exit; sed -i 1d /tmp/filab; set -- $l
RES=${2:-1024} timeout 900 /home/claude/fer/pesado -x nice -n 5 python3 -u $1.py 2>&1 | grep --line-buffered -v "^Info\|^Fra\|^$\|Saved\|^Bake\|^INFO" > /tmp/$1.log; echo "$1 $(date +%T)" >> /tmp/filab.feito; (timeout 900 /home/claude/fer/pesado node /tmp/arte/ver2.mjs $1 >> /tmp/$1.log 2>&1 &); done
