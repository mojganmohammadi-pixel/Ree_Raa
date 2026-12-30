# "Water Without Shape": low drone, felt piano, water drops tuned to the chord. No loop, no beat.
import json,subprocess,numpy as np
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve
from scipy.io import wavfile
import sys; sys.argv=['x']
SR=48000; ME=json.load(open('meta.json')); B={m['key']:m for m in ME}; T=ME[-1]['start']+ME[-1]['frames']/24; N=int(SR*(T+6)); rng=np.random.default_rng(5)
S={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11,'Bb':10}; midi=lambda n:12*(int(n[-1])+1)+S[n[:-1]]; hz=lambda n:440*2**((midi(n)-69)/12)
have={12*(o+1)+v:f'{k}{o}v6.mp3' for o in range(9) for k,v in(('C',0),('D#',3),('F#',6),('A',9))}; ca={}
def piano(n):
    if n not in ca:
        m=midi(n);b=min((k for k in have if 24<=k<=96),key=lambda k:abs(k-m));r=int(SR*2**((m-b)/12))
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','pn/package/audio/'+have[b],'-af',f'aresample={SR},asetrate={r},aresample={SR}','-t','9','-ac','2','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
        i=np.argmax(np.abs(x).max(1)>.01*np.abs(x).max());x=x[max(0,i-200):];ca[n]=x/np.sqrt((x[:SR]**2).mean())*.1
    return ca[n]
P=np.zeros((N,2));D=np.zeros((N,2));PAD=np.zeros((N,2))
def note(n,t,g,p=0):
    x=piano(n);i=int(t*SR);x=x[:N-i];P[i:i+len(x)]+=x*g*np.array([1-max(0,p),1+min(0,p)])
def bow(n,t0,t1,g,a=6,r=6,bright=900):
    i=int(t0*SR);j=min(N,int((t1+r)*SR));t=np.arange(j-i)/SR;e=np.clip(t/a,0,1)*np.clip((t1-t0+r-t)/r,0,1);e=e*e*(3-2*e);f=hz(n)
    for v in range(4):
        ph=2*np.pi*f*2**((v-1.5)*4/1200)*t+rng.uniform(0,6.3)+.25*np.sin(2*np.pi*(.11+.05*v)*t)
        sw=.8+.2*np.sin(2*np.pi*(.05+.013*v)*t+v);x=sum(np.sin(k*ph)/k**1.3*np.exp(-k*f/bright) for k in range(1,9))*e*g*sw;p=.5+.42*(v-1.5)/1.5
        PAD[i:j,0]+=x*np.sqrt(1-p);PAD[i:j,1]+=x*np.sqrt(p)
def drop(t,n,g,p=0):       # a bubble ringing: pitch rises as it closes
    f=hz(n);q=np.arange(int(.5*SR))/SR;x=np.sin(2*np.pi*(f*q+f*.9*q*q))*np.exp(-q*17)*np.clip(q/.0015,0,1);x2=np.sin(2*np.pi*f*1.9*q)*np.exp(-q*60)*.35
    c=rng.normal(size=len(q))*np.exp(-q*500)*.12
    for d,y in((0,c+x2),(.045,x)):
        i=int((t+d)*SR)
        if i<N: y=y[:N-i]; D[i:i+len(y)]+=(y*g)[:,None]*np.array([1-max(0,p),1+min(0,p)])
from water import np as _n
import film
s=film.st
for k,ds in film.DROPS.items():
    for i,(x,y,t0,a,r) in enumerate(ds): drop(s(k)+t0,['D6','A5','E6','C6','D5'][i%5] if k=='drop' else 'D5',(.17,.10)[a<.04],x*1.5); 
c=B['four']['caps']; drop(s('four')+c[1][0]+.35,'A5',.13,-.5); drop(s('four')+c[1][0]+4.6,'E6',.09,-.5); drop(s('vessel')+B['vessel']['caps'][1][0]+1.0,'E6',.08)
# distant drops, sparse, only where the pictures are quiet
for k,L in dict(question=[2,7.2,12],ask=[1,5.5,11]).items():
    for q in L: drop(s(k)+q,rng.choice(['A6','E6','D6']),.035,rng.uniform(-.8,.8))
# harmony: D without a third, never resolved
q=lambda k,u=0:s(k)+u
bow('D2',1.5,q('river'),.5); bow('A2',4,q('four'),.30); bow('E4',q('drop',10),q('stream',6),.045)
bow('G2',q('river',-3),q('vessel'),.38); bow('D3',q('river',-2),q('vessel',4),.25); bow('B3',q('river'),q('four',8),.06)
bow('C2',q('vessel',-2),q('question',2),.45); bow('G3',q('vessel',4),q('question',3),.10); bow('E4',q('vessel',11),q('question',5),.055,4)
bow('A2',q('question'),q('title',-2.5),.34); bow('E3',q('question',5),q('title',-2.5),.13)
bow('D2',q('title',2.6),q('change',2),.62,2.5); bow('A2',q('title',2.6),q('measure',9),.32,3); bow('F3',q('title',3),q('measure',10),.13,3); bow('C4',q('title',3.4),q('measure',4),.07,3)
bow('Bb2',q('measure',7),q('ink',1),.30); bow('F3',q('change'),q('ink',2),.12)
bow('G2',q('ink',-1),q('states',2),.34); bow('D3',q('ink'),q('states',3),.2); bow('A3',q('ink',3),q('states'),.08)
SW=[q('states',x[0]) for x in B['states']['caps']]
bow('D3',SW[1]-.5,SW[2],.12,1.5,2); bow('D2',SW[2]-.5,SW[3],.75,1.2,1.6); bow('E4',SW[3],SW[4]-.2,.09,.6,1.2); bow('D2',SW[5]-.3,q('ask',1),.9,1.6,5); bow('A2',SW[5]-.2,q('ask',4),.5,1.8,5); bow('E3',SW[5],q('ask',4),.2,1.8,5)
bow('C2',q('ask',3),q('welcome',4),.42); bow('G2',q('ask',4),q('welcome',4),.26); bow('D4',q('ask',7),q('welcome',4.5),.05)
for n,t,g,p in [('A4',2.3,.5,.2),('D4',6.6,.42,-.2),('E5',10.6,.32,.3),('A3',14.6,.4,0),('E4',q('stream',.4),.42,.2),('B4',q('stream',5),.34,-.3),('D5',q('stream',8.8),.3,.3),('G3',q('river',.4),.5,0),('D4',q('river',2.6),.35,.2),
 ('A4',q('four',c[1][0]),.36,-.5),('B4',q('four',c[1][0]+1.05),.36,-.15),('D5',q('four',c[1][0]+2.3),.36,.15),('G5',q('four',c[1][0]+3.5),.34,.5),
 ('C4',q('vessel',.5),.42,0),('G4',q('vessel',5.4),.34,.2),('E4',q('vessel',9),.34,-.2),('D5',q('vessel',12.2),.32,.3),('C5',q('vessel',13.1),.28,.1),('G4',q('vessel',14.2),.28,-.1),
 ('A3',q('question',.5),.42,0),('E4',q('question',4.2),.36,.2),('A4',q('question',8.6),.3,-.2),('B4',q('question',11.6),.27,.2),
 ('D3',q('title',3.05),.8,0),('A4',q('title',4.0),.4,.2),('F4',q('title',5.2),.36,-.2),
 ('D4',q('measure',2),.36,.1),('F4',q('measure',6.2),.34,-.1),('E4',q('measure',7.2),.32,.1),('Bb3',q('measure',10.4),.4,0),
 ('F4',q('change',.4),.34,.1),('C5',q('change',3.4),.3,.3),('D4',q('change',7.6),.36,-.2),
 ('G3',q('ink',.1),.46,0),('D4',q('ink',2.2),.36,.1),('A4',q('ink',4.6),.32,.25),('B4',q('ink',7.2),.3,-.2),('E5',q('ink',9.8),.26,.2),
 ('A4',SW[1]+.6,.32,0),('D2',SW[2]+.1,.9,0),('D3',SW[2]+.9,.5,0),*[(x,SW[3]+.05+.17*i,.3,(-1)**i*.5) for i,x in enumerate(['A4','D5','E5','A5','E5','D5','A4','E5','A5'])],
 ('D2',SW[5]+.1,1.1,0),('A2',SW[5]+.35,.8,0),('D3',SW[5]+.6,.7,0),('E4',SW[5]+1.1,.45,.2),
 ('C4',q('ask',2.6),.38,0),('G4',q('ask',6.2),.32,.2),('D5',q('ask',9.6),.3,-.2),('D4',q('welcome',.2),.36,0),('A4',q('welcome',B['welcome']['caps'][0][1]+1.7),.36,.2)]: note(n,t+.02,g,p)
P=sosfilt(butter(1,2300,'low',fs=SR,output='sos'),P,axis=0)
L=int(5.5*SR);ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/SR*1.3)[:,None];ir=sosfilt(butter(2,[160,3800],'band',fs=SR,output='sos'),ir,axis=0);ir[:int(.022*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
PAD*=.05; wet=np.stack([fftconvolve((P+PAD*.6+D*1.5)[:,k],ir[:,k])[:N] for k in(0,1)],1)
# running water, only while the stream and the river are on screen
nz=sosfilt(butter(2,[350,2400],'band',fs=SR,output='sos'),rng.normal(size=(N,2)),axis=0); t=np.arange(N)/SR; lf=np.interp(t,np.arange(0,T+8,.35),rng.uniform(.5,1,int((T+8)/.35)+1))
run=np.interp(t,[s('stream')-1.2,s('stream')+1.5,s('river'),s('four')-1,s('four')+2.5],[0,.6,1,.8,0]); nz*=(run*lf*.0075)[:,None]
sil=np.interp(t,[SW[4]-.35,SW[4]+.15,SW[5]-.35,SW[5]],[1,.04,.04,1])       # "sometimes silent"
mix=sosfiltfilt(butter(2,32,'high',fs=SR,output='sos'),(P+PAD+wet*.34)*sil[:,None]+D+nz,axis=0)[:int(T*SR)]
f=int(2.5*SR);mix[-f:]*=np.linspace(1,0,f)[:,None]; wavfile.write('music.wav',SR,(mix/np.abs(mix).max()*.85).astype(np.float32))
subprocess.run(['ffmpeg','-v','error','-y','-i','voice.wav','-i','music.wav','-filter_complex',f"[0:a]aresample=48000,highpass=f=70,aformat=channel_layouts=stereo,volume=1.7,apad,asplit[v][k];[1:a]loudnorm=I=-21:TP=-3:LRA=14,aresample=48000[m];[m][k]sidechaincompress=threshold=0.03:ratio=3:attack=150:release=900[d];[d][v]amix=inputs=2:duration=first:normalize=0,volume=1.0,alimiter=limit=0.8:level=0,loudnorm=I=-16:TP=-1.5:LRA=14,aresample=48000[a]",'-map','[a]','-t',str(T),'-c:a','aac','-b:a','256k','mix.m4a'],check=True)
for f in('music.wav','mix.m4a'): print(f,[l.strip() for l in subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr.splitlines() if 'I:' in l or 'Peak:' in l or 'LRA:' in l])
