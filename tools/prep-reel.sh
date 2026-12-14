#!/bin/bash
# Готує рилс для Buffer (Instagram / TikTok / YouTube).
# Використання: tools/prep-reel.sh вхід.mp4 вихід.mp4
#
# ГОЛОВНЕ: asetpts=N/SR/TB перебудовує часові мітки звуку підряд.
# У нарізаних рилсах (усі 01–54 і «Цифрове воскресіння») часові мітки звуку зламані:
# ~117 аудіопакетів (≈2,5 с мови) записані в проміжок 0,6–1,15 с, далі «дірка» 2,4 с.
# Локальний плеєр грає звук підряд і все звучить нормально, а Instagram/TikTok/YouTube
# перекодовують за мітками → на 1–4 с каша/шум і тиша. Тому ffmpeg без asetpts це НЕ лікує.
# Також: +1 с нерухомого кадру й тиші на старті, без B-кадрів і edit list.
set -e
ffmpeg -v error -y -i "$1" -filter_complex \
 "[0:v]fps=30,setpts=N/30/TB,tpad=start_duration=1:start_mode=clone,format=yuv420p,setsar=1[v];[0:a]asetpts=N/SR/TB,aresample=48000,adelay=1000:all=1,asetpts=N/SR/TB[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 19 -profile:v high -level 4.0 -bf 0 -g 30 -keyint_min 30 -sc_threshold 0 \
 -c:a aac -b:a 128k -ar 48000 -ac 2 -use_editlist 0 -movflags +faststart "$2"
# Перевірка: пакети звуку мають іти рівно (1024 семпли), без «дірок».
ffprobe -v error -select_streams a -show_packets -show_entries packet=pts,duration -of csv=p=0 "$2" | \
 awk -F, '{if($2<1000) s++; if(NR>1 && $1-p>m) m=$1-p; p=$1} END{ if (s>1 || m>1100) {print "ПОМИЛКА: звук зі зламаними мітками"; exit 1} else print "OK: звук рівний" }'
