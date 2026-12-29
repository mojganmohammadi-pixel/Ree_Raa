import json,subprocess
m=json.load(open('meta.json')); T=m[-1]['start']+m[-1]['frames']/24
S='/mnt/project-files/instagram-antonioni/songs/Erosion of Silence.mp3'
# one song, two passes joined by a 6 s crossfade, quieter under the voice
first=195; second=T-first+6; st=251.6-second
f=(f"[1:a]atrim=0:{first},asetpts=PTS-STARTPTS[a1];[1:a]atrim={st}:{st+second},asetpts=PTS-STARTPTS[a2];[a1][a2]acrossfade=d=6:c1=qsin:c2=qsin,aresample=48000,volume=0.62,afade=t=in:d=1.5,afade=t=out:st={T-7}:d=7[mu];"
 "[0:a]aresample=48000,highpass=f=70,aformat=channel_layouts=stereo,volume=1.7,asplit[v][k];[k]apad[k2];[mu][k2]sidechaincompress=threshold=0.02:ratio=7:attack=120:release=1100[md];[v]apad[v2];[md][v2]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]")
b=[x for x in m if x['key']=='bande'][0]; g0=b['start']+b['caps'][2][1]+.05; g1=b['start']+b['caps'][3][0]-.15
f=f.replace('aresample=48000[a]',f"aresample=48000,volume='1-min(1,max(0,(t-{g0})/0.12))+min(1,max(0,(t-{g1})/1.8))':eval=frame[a]")
subprocess.run(['ffmpeg','-v','error','-y','-i','voice.wav','-i',S,'-filter_complex',f,'-map','[a]','-t',str(T),'-c:a','aac','-b:a','192k','mix.m4a'],check=True); print(T,st)
