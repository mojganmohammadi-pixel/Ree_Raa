# bash fin.sh : join the parts, encode 4 pieces at once, add the sound
set -e
python3 - <<'P'
import json
M=json.load(open('meta.json')); T=sum(m['frames'] for m in M); g=[[],[],[],[]]; s=0
for m in M: g[min(3,int(s*4/T))].append(m['key']); s+=m['frames']
for i,k in enumerate(g): open(f'l{i}.txt','w').write(''.join(f"file 'parts/{x}.mp4'\n" for x in k))
P
L=$(ffmpeg -hide_banner -i mix.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | grep -A14 '^{' )
v(){ echo "$L" | grep "\"$1\"" | sed 's/.*: "\(.*\)".*/\1/'; }
ffmpeg -v error -y -i mix.wav -af "volume=$(python3 -c "print(round(-16-($(v input_i)),2))")dB,alimiter=limit=0.84:level=false" -ar 48000 -c:a aac -b:a 112k a.m4a
for i in 0 1 2 3; do ffmpeg -v error -y -f concat -safe 0 -i l$i.txt -c:v libx264 -preset slow -tune animation -crf ${Q:-25} -g 96 -bf 5 -pix_fmt yuv420p -threads 1 h$i.mp4 & done; wait
for i in 0 1 2 3; do echo "file 'h$i.mp4'"; done > h.txt
ffmpeg -v error -y -f concat -safe 0 -i h.txt -i a.m4a -map 0:v -map 1:a -c copy -movflags +faststart ../How-to-See_01_Paris-Texas_1080p.mp4
for i in 0 1 2 3; do ffmpeg -v error -y -i h$i.mp4 -vf scale=1280:-2:flags=lanczos -c:v libx264 -preset slow -tune animation -crf 25 -pix_fmt yuv420p -threads 1 p$i.mp4 & done; wait
for i in 0 1 2 3; do echo "file 'p$i.mp4'"; done > p.txt
ffmpeg -v error -y -f concat -safe 0 -i p.txt -i a.m4a -map 0:v -map 1:a -c copy -movflags +faststart ../How-to-See_01_Paris-Texas.mp4
ls -la ../How*
