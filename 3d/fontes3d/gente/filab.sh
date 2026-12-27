#!/bin/bash
# fila de criaturas: uma linha por nome em /tmp/filab; roda enquanto houver
while :; do l=$(head -1 /tmp/filab 2>/dev/null); if [ -z "$l" ]; then sleep 3; continue; fi; [ "$l" = fim ] && exit; sed -i 1d /tmp/filab; set -- $l; timeout 900 ./fazb.sh $1 f3bpc ${2:-1024}; echo "$1 $(date +%T)" >> /tmp/filab.feito; done
