#!/bin/sh
# monta.sh <campeão> <pasta dos quadros>: quadros + trilha -> cenas/<campeão>.mp4, com entrada e saída em preto
set -e; c=$1; q=$2; n=$(ls "$q"/*.png | wc -l); f=$(python3 -c "print($n/24-1.1)"); d=$(python3 -c "print($n/24)")
ffmpeg -v error -y -framerate 24 -pattern_type glob -i "$q/*.png" -i /tmp/cenas/$c.wav -t $d -vf "fade=t=in:d=0.7,fade=t=out:st=$f:d=1.1,format=yuv420p" -c:v libx264 -preset slow -crf 21 -profile:v high -level 4.0 -movflags +faststart -g 48 -c:a aac -b:a 128k "$(dirname "$0")/../../cenas/$c.mp4"
