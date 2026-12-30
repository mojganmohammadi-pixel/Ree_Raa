# finish an episode: join chapters, make the phone copy.  fin.sh NN Name
cd /tmp/w/ep$1; mkdir -p hv; cp -n ../ep6/chap.sh ../ep6/hv.sh .
for i in 1 2 3 4 5 6 7 8 9; do grep -q "^c0$i v=" chk.log 2>/dev/null || echo c0$i; done | xargs -r -P 3 -I{} sh chap.sh {} >> chk.log 2>&1
for i in 1 2 3 4 5 6 7 8 9; do echo "file 'ch_c0$i.mov'"; done > cl.txt; for i in 1 2 3 4 5 6 7 8 9; do echo "file 'hv/c0$i.mp4'"; done > hl.txt
ffmpeg -v error -y -f concat -safe 0 -i cl.txt -vn -c:a pcm_s16le full.wav; ffmpeg -v error -y -i full.wav -c:a aac -b:a 128k full.m4a
for i in 1 2 3 4 5 6 7 8 9; do [ -s hv/c0$i.mp4 ] || echo c0$i; done | xargs -r -P 3 -I{} sh hv.sh ch_{}.mov {} > hv.log 2>&1
ffmpeg -v error -y -f concat -safe 0 -i hl.txt -i full.m4a -map 0:v -map 1:a -c copy -tag:v hvc1 -movflags +faststart Ep$1H.mp4
echo "frames $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 Ep$1H.mp4) dur $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 Ep$1H.mp4)" >> chk.log
ffmpeg -v error -xerror -i Ep$1H.mp4 -f null - >> chk.log 2>&1; ffmpeg -hide_banner -nostats -i full.wav -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E " I:|Peak:" >> chk.log; echo DONE >> chk.log
