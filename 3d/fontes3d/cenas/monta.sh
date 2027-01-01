#!/bin/sh
# monta.sh <campeão> <mestre.mp4> [início:fim:ganho ...]: mestre sem som (x264 crf 12, feito no PC a partir dos quadros) + trilha -> cenas/<campeão>.mp4, com entrada e saída em preto.
# Cada trecho abaixa a trilha para a fala passar. Drácula: 2.6:4.3:0.6 25.2:27.4:0.34
set -e; c=$1; q=$2; shift 2; d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$q"); f=$(python3 -c "print($d-1.1)")
g=$(python3 -c "
import sys
print('*'.join(['1']+['(1-%g*clip((t-%g)/0.5,0,1)*clip((%g-t)/0.7,0,1))'%(1-float(k),float(a)-.5,float(b)+.7) for a,b,k in (x.split(':') for x in sys.argv[1:])]))" "$@")
ffmpeg -nostdin -v error -y -i "$q" -i /tmp/cenas/$c.wav -t $d -vf "fade=t=in:d=0.7,fade=t=out:st=$f:d=1.1,format=yuv420p" -af "volume='$g':eval=frame" -c:v libx264 -preset slow -b:v 1900k -maxrate 3800k -bufsize 5000k -profile:v high -level 4.0 -movflags +faststart -g 48 -c:a aac -b:a 128k "$(dirname "$0")/../../cenas/$c.mp4"
