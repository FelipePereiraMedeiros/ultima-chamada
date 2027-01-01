#!/bin/sh
# monta.sh <campeão> <mestre.mp4>: mestre sem som (x264 crf 12, feito no PC a partir dos quadros) + trilha -> cenas/<campeão>.mp4, com entrada e saída em preto
set -e; c=$1; q=$2; d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$q"); f=$(python3 -c "print($d-1.1)")
ffmpeg -nostdin -v error -y -i "$q" -i /tmp/cenas/$c.wav -t $d -vf "fade=t=in:d=0.7,fade=t=out:st=$f:d=1.1,format=yuv420p" -c:v libx264 -preset slow -b:v 1900k -maxrate 3800k -bufsize 5000k -profile:v high -level 4.0 -movflags +faststart -g 48 -c:a aac -b:a 128k "$(dirname "$0")/../../cenas/$c.mp4"
