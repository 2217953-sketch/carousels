#!/bin/bash
# Instagram-версія рилсу: виправлені мітки звуку (asetpts), БЕЗ секунди цифрової тиші й стоп-кадру,
# м'яке наростання звуку 0,3 с. Використання: tools/prep-reel-ig.sh вхід.mp4 вихід.mp4
set -e
ffmpeg -v error -y -i "$1" -filter_complex \
 "[0:v]fps=30,setpts=N/30/TB,format=yuv420p,setsar=1[v];[0:a]asetpts=N/SR/TB,aresample=48000,afade=t=in:st=0:d=0.3,asetpts=N/SR/TB[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 19 -profile:v high -level 4.0 -bf 0 -g 30 -keyint_min 30 -sc_threshold 0 \
 -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart "$2"
ffprobe -v error -select_streams a -show_packets -show_entries packet=pts,duration -of csv=p=0 "$2" | \
 awk -F, '{if($2<1000) s++; if(NR>1 && $1-p>m) m=$1-p; p=$1} END{ if (s>1 || m>1100) {print "ПОМИЛКА: звук зі зламаними мітками"; exit 1} else print "OK: звук рівний" }'
