# look.py N k: a sheet of stills, every k-th Persian cue, picture + both captions
import sys,re,subprocess,glob,os
from concurrent.futures import ThreadPoolExecutor
N=int(sys.argv[1]); k=int(sys.argv[2]); n=f'{N:02d}'; J=[]
for f in sorted(glob.glob(f'/tmp/w/fa/ass/{n}_c*.ass')):
    c=f[-7:-4]; src=f'/tmp/w/ep{N}/ch_{c}.mov' if not(N==6 and c=='c01') else '/tmp/w/master.mp4'
    for l in open(f,encoding='utf-8'):
        if l.startswith('Dialogue'):
            q=l.split(',',9); s=lambda x:sum(float(a)*b for a,b in zip(x.split(':'),(3600,60,1))); J.append((src,f,(s(q[1])+s(q[2]))/2,q[3]))
J=[j for i,j in enumerate(J) if i%k==0 or j[3]=='name']; os.makedirs('/tmp/w/fa/lk',exist_ok=True)
def go(a):
    i,(s,f,t,_)=a; subprocess.run(['ffmpeg','-v','error','-y','-threads','1','-ss',str(t),'-copyts','-i',s,'-frames:v','1','-vf',f'scale=1280:720,ass={f}:fontsdir=/tmp/w/fa/fonts,scale=480:-1:flags=area',f'/tmp/w/fa/lk/{n}_{i:03d}.png'],check=True)
for x in glob.glob(f'/tmp/w/fa/lk/{n}_*.png'): os.remove(x)
list(ThreadPoolExecutor(3).map(go,enumerate(J)))
subprocess.run(['ffmpeg','-v','error','-y','-i',f'/tmp/w/fa/lk/{n}_%03d.png','-vf',f'tile=4x{(len(J)+3)//4}:padding=3','-frames:v','1','-update','1',f'/tmp/w/fa/look{n}.jpg']); print(len(J))
