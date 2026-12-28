# shared music tools: sampled piano + synthesized strings + room, wrapped so every piece loops without a seam
import numpy as np,subprocess,sys
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;P='/tmp/arc/pkg/audio/';S={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11,'Bb':10,'Eb':3,'Ab':8,'C#':1}
midi=lambda n:12*(int(n[-1])+1)+S[n[:-1]]
have={12*(o+1)+v:f'{k}{o}v6.mp3' for o in range(9) for k,v in(('C',0),('D#',3),('F#',6),('A',9))};cache={}
def piano(n):
    if n not in cache:
        m=midi(n);b=min((k for k in have if 24<=k<=96),key=lambda k:abs(k-m));r=int(SR*2**((m-b)/12))
        raw=subprocess.run(['ffmpeg','-v','error','-i',P+have[b],'-af',f'aresample={SR},asetrate={r},aresample={SR}','-t','9','-ac','2','-f','f32le','-'],capture_output=True).stdout
        x=np.frombuffer(raw,np.float32).reshape(-1,2).astype(float);i=np.argmax(np.abs(x).max(1)>.01*np.abs(x).max());x=x[max(0,i-200):]
        cache[n]=x/np.sqrt((x[:SR]**2).mean())*.1
    return cache[n]
def make(out,notes,bows,D=17.0,gate=None,room=.27,target=-15):
    """notes: (name,time,gain[,pan]); bows: (name,start,end,gain[,attack,release])"""
    N=int(SR*(D+9));dry=np.zeros((N,2));pad=np.zeros((N,2));t=np.arange(N)/SR;rng=np.random.default_rng(7)
    for n,t0,g,*p in notes:
        x=piano(n);i=int((t0+.02)*SR);x=x[:N-i];p=p[0] if p else 0
        dry[i:i+len(x)]+=x*g*np.array([1-max(0,p),1+min(0,p)])
    dry=sosfilt(butter(1,3200,'low',fs=SR,output='sos'),dry,axis=0)
    for n,t0,t1,g,*ar in bows:
        a,r=ar if ar else(2.2,2.4);f=440*2**((midi(n)-69)/12);e=np.clip((t-t0)/a,0,1)*np.clip((t1+r-t)/r,0,1);e=e*e*(3-2*e)
        for v in range(6):
            vib=.0022*np.sin(2*np.pi*(4.6+.25*v)*t+v)*np.clip((t-t0-1)/2,0,1)
            ph=np.cumsum(2*np.pi*f*2**((v-2.5)*3.2/1200)*(1+vib))/SR+rng.uniform(0,6.28)
            x=sum(np.sin(k*ph)/k**1.25*np.exp(-k*f/1500) for k in range(1,13));p=.5+.4*(v-2.5)/2.5
            pad[:,0]+=x*e*g*np.sqrt(1-p);pad[:,1]+=x*e*g*np.sqrt(p)
    pad*=.021;L=int(4.5*SR);ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/SR*1.55)[:,None]
    ir=sosfilt(butter(2,[180,3600],'band',fs=SR,output='sos'),ir,axis=0);ir[:int(.018*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
    wet=np.stack([fftconvolve((dry+pad*.7)[:,c],ir[:,c])[:N] for c in(0,1)],1)
    mix=sosfiltfilt(butter(2,35,'high',fs=SR,output='sos'),dry+pad+wet*room,axis=0)
    K=int(D*SR);tail=mix[K:].copy();f=SR*2;tail[-f:]*=np.linspace(1,0,f)[:,None];mix=mix[:K];mix[:len(tail)]+=tail
    if gate is not None:mix*=gate(np.arange(K)/SR)[:,None]
    wavfile.write(out+'_raw.wav',SR,(mix/np.abs(mix).max()*.9).astype(np.float32))
    def L_(f):
        e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr
        return [float(l.split()[1]) for l in e.splitlines() if 'I:' in l or 'Peak:' in l]
    g=target-L_(out+'_raw.wav')[0]
    subprocess.run(['ffmpeg','-v','error','-y','-i',out+'_raw.wav','-af',f'volume={g}dB,alimiter=limit=0.82:level=0:attack=3:release=80,aresample={SR}',out+'.wav'],check=True)
    print(out,'loudness/peak',L_(out+'.wav'),'seam',np.abs(mix[0]-mix[-1]).max().round(4),flush=True)
