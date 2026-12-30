# finish an episode: join chapters, put the Persian line on, make the phone copy.  fin.sh N [workers]
P=${2:-3}; NN=$(printf %02d $1); cd /tmp/w/ep$1; cp -n ../ep6/chap.sh .; CH="1 2 3 4 5 6 7 8 9"
if [ $1 = 6 ]; then C="c01 c02 c03 c04 c05 c06 c07 c08 c09 c10"; ln -sf ../master.mp4 ch_c01.mov; ffmpeg -v error -y -i WaterH.mp4 -vn -c copy full.m4a; ffmpeg -v error -y -i full.m4a full.wav
else C="c01 c02 c03 c04 c05 c06 c07 c08 c09"
 for c in $C; do grep -q "^$c v=" chk.log 2>/dev/null || echo $c; done | xargs -r -P $P -I{} sh chap.sh {} >> chk.log 2>&1
 for c in $C; do echo "file 'ch_$c.mov'"; done > cl.txt
 ffmpeg -v error -y -f concat -safe 0 -i cl.txt -vn -c:a pcm_s16le full.wav; ffmpeg -v error -y -i full.wav -c:a aac -b:a 128k full.m4a; fi
while [ ! -s ../fa/$NN.txt ]; do sleep 3; done; python3 ../fa/asschap.py $1 >> chk.log 2>&1
for c in $C; do echo "file 'hvfa/$c.mp4'"; done > hl2.txt
for c in $C; do [ -s hvfa/$c.mp4 ] || echo $c; done | xargs -r -P $P -I{} sh ../hvfa.sh ch_{}.mov {} $NN > hv.log 2>&1
ffmpeg -v error -y -f concat -safe 0 -i hl2.txt -i full.m4a -map 0:v -map 1:a -c copy -tag:v hvc1 -movflags +faststart Ep$1F.mp4
echo "frames $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 Ep$1F.mp4) dur $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 Ep$1F.mp4)" >> chk.log
ffmpeg -v error -xerror -i Ep$1F.mp4 -f null - >> chk.log 2>&1; ffmpeg -hide_banner -nostats -i full.wav -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E " I:|Peak:" >> chk.log; echo DONEFA >> chk.log
