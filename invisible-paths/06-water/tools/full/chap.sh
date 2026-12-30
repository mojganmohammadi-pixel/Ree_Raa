# join the parts of one chapter with its sound, then look for black, frozen or silent stretches
c=$1; ls parts/${c}_??.mp4 | sed "s/^/file '/;s/$/'/" > j_$c.txt
ffmpeg -v error -y -f concat -safe 0 -i j_$c.txt -i ${c}_x.wav -map 0:v -map 1:a -c:v copy -c:a pcm_s16le ch_$c.mov
echo "$c v=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 ch_$c.mov) want=$(python3 -c "import json;print(sum(m['frames'] for m in json.load(open('$c.json'))))") a=$(ffprobe -v error -select_streams a -show_entries stream=duration -of csv=p=0 ch_$c.mov)"
ffmpeg -hide_banner -nostats -skip_frame nokey -i ch_$c.mov -vf "scale=320:-1,tile=8x5:padding=4" -an -fps_mode passthrough -frames:v 1 -update 1 -y sh_$c.jpg 2>/dev/null
ffmpeg -hide_banner -nostats -threads 1 -i ch_$c.mov -vf "scale=480:-1,blackdetect=d=1.2:pix_th=.09,freezedetect=n=-62dB:d=4" -af silencedetect=n=-52dB:d=3.5 -f null - 2>&1 | grep -E "black_start|freeze_(start|dur)|silence_(start|end)" | sed "s/^/$c /" | cut -c1-130
