# nine pieces for Water, one for each part; every picture event (drop, step, string) has its own sound at the same moment
import sys,subprocess,json,numpy as np
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve
from scipy.io import wavfile
cid=sys.argv[1]; sys.argv=['x']
import film6 as F, vis as V
SR=48000; ci,title,SS=F.load(cid); T=SS[-1]['t0']+SS[-1]['D']; N=int(SR*(T+7)); rng=np.random.default_rng(40+ci)
S={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11,'Bb':10,'Eb':3,'F#':6}; midi=lambda n:12*(int(n[-1])+1)+S[n[:-1]]; hz=lambda n:440*2**((midi(n)-69)/12)
have={12*(o+1)+v:f'{k}{o}v6.mp3' for o in range(9) for k,v in(('C',0),('D#',3),('F#',6),('A',9))}; ca={}
A_=lambda:np.zeros((N,2),np.float32)
P,Q,D,PAD,PC=A_(),A_(),A_(),A_(),A_()      # piano, plucks, drops, pads+cello, percussion
def add(B,t,x,g,p=0):
    i=int(t*SR)
    if i<0 or i>=N: return
    x=x[:N-i]; x=x if x.ndim==2 else x[:,None]; B[i:i+len(x)]+=(x*g*np.array([1-max(0,p),1+min(0,p)])).astype(np.float32)
def piano(n,t,g,p=0):
    if n not in ca:
        m=midi(n);b=min((k for k in have if 24<=k<=96),key=lambda k:abs(k-m));r=int(SR*2**((m-b)/12))
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','/tmp/w/pn/package/audio/'+have[b],'-af',f'aresample={SR},asetrate={r},aresample={SR}','-t','9','-ac','2','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
        i=np.argmax(np.abs(x).max(1)>.01*np.abs(x).max());x=x[max(0,i-200):];ca[n]=x/np.sqrt((x[:SR]**2).mean())*.1
    add(P,t,ca[n],g,p)
def pluck(n,t,g,p=0):
    k=('pl',n)
    if k not in ca:
        f=hz(n);q=np.arange(int(4.5*SR))/SR;ca[k]=.16*sum(np.sin(2*np.pi*f*h*np.sqrt(1+.00025*h*h)*q+h)*abs(np.sin(np.pi*h*.19))/h**.75*np.exp(-q*(.75+.42*h)*(f/200)**.35) for h in range(1,15))*np.clip(q/.0012,0,1)
    add(Q,t,ca[k],g,p)
def bow(n,t0,t1,g,a=6,r=6,bright=900,B=None):
    i=int(max(0,t0)*SR);j=min(N,int((t1+r)*SR))
    if j<=i: return
    t=np.arange(j-i)/SR;e=np.clip(t/a,0,1)*np.clip((t1-t0+r-t)/r,0,1);e=e*e*(3-2*e);f=hz(n); o=np.zeros((j-i,2))
    for v in range(4):
        ph=2*np.pi*f*2**((v-1.5)*4/1200)*t+rng.uniform(0,6.3)+.25*np.sin(2*np.pi*(.11+.05*v)*t); sw=.8+.2*np.sin(2*np.pi*(.05+.013*v)*t+v); K=[k for k in range(1,9) if k*f<5000 and np.exp(-k*f/bright)>.004]
        x=sum(np.sin(k*ph)/k**1.3*np.exp(-k*f/bright) for k in K)*e*sw;p=.5+.42*(v-1.5)/1.5; o[:,0]+=x*np.sqrt(1-p);o[:,1]+=x*np.sqrt(p)
    PAD[i:j]+=(o*g*.05).astype(np.float32)
def cello(n,t0,t1,g,p=0):
    i=int(t0*SR);L=int((t1-t0+1.2)*SR);t=np.arange(L)/SR;e=np.clip(t/.55,0,1)**1.3*np.clip((t1-t0+1.2-t)/1.3,0,1);f=hz(n);ph=np.cumsum(2*np.pi*f*(1+.0035*np.sin(2*np.pi*5.1*t+1)*np.clip((t-.6)/1.2,0,1)))/SR
    form=lambda q:1/(1+(q/900)**2)+.5*np.exp(-((q-1500)/500)**2)
    x=sum(np.sin(k*ph+k*k)/k**.9*form(k*f) for k in range(1,18) if k*f<6000)*e; nz=sosfilt(butter(2,[300,2500],'band',fs=SR,output='sos'),rng.normal(size=L))*.05*e; add(PAD,t0,(x+nz)*.045,g,p)
def wood(t,g,p=0,f=410):
    q=np.arange(int(.35*SR))/SR;x=sum(a*np.sin(2*np.pi*f*r*q)*np.exp(-q*d) for a,r,d in((1,1,32),(.6,2.42,55),(.3,4.1,90)))+rng.normal(size=len(q))*np.exp(-q*400)*.25; add(PC,t,x*.22,g,p)
def deep(t,g,p=0,f=52):
    q=np.arange(int(1.6*SR))/SR;x=np.sin(2*np.pi*(f*q+9*(1-np.exp(-q*22))/22*3))*np.exp(-q*3.2)*np.clip(q/.004,0,1);add(PC,t,x*.5,g,p)
def breath(t,g,L=3.2):
    q=np.arange(int(L*SR))/SR;x=sosfilt(butter(2,[500,2600],'band',fs=SR,output='sos'),rng.normal(size=len(q)))*np.sin(np.pi*q/L)**2; add(PC,t,x*.10,g,0)
def drop(t,n,g,p=0):
    f=hz(n);q=np.arange(int(.5*SR))/SR;x=np.sin(2*np.pi*(f*q+f*.9*q*q))*np.exp(-q*17)*np.clip(q/.0015,0,1);x2=np.sin(2*np.pi*f*1.9*q)*np.exp(-q*60)*.35;c=rng.normal(size=len(q))*np.exp(-q*500)*.12
    add(D,t,c+x2,g,p);add(D,t+.045,x,g,p)
# ---- sounds that belong to the pictures
SCALE=['D3','A3','D4','E4','G4','A4','D5']
for s in SS:
    t0=s['t0'];k=s['kind']
    if k=='water':
        for i,d in enumerate(V.drops_of(s)): drop(t0+d[2],['D6','A5','E6','C6','D5'][i%5],.15 if d[3]>.04 else .10,d[0]*1.5)
    if k in('vessels',): drop(t0+1.5,'E6',.08);drop(t0+9,'A5',.07)
    if k=='centre': [drop(t0+.6+2.6*i,'D5' if i%2 else 'A5',.085*.93**i) for i in range(int((s['D']-1)/2.6))]
    if k=='scale':
        drop(t0+.9,'A5',.13,-.3);drop(t0+1.7,'E6',.13,.3);r=np.random.default_rng(9)
        for i in range(110):
            t=5+9*np.sqrt(i/110)
            if t<s['D']-2: drop(t0+t,rng.choice(['D5','E5','A5','D6','E6','G5']),.028*(1-.5*i/110),rng.uniform(-.9,.9))
    if k=='steps': [drop(t0+t,('D5','A4')[i%2],.10,(-.65,.65)[i%2]) for i,t in enumerate(x for x in V.step_times(s) if x<s['D']-.5)]
    if k=='rhythm': [(drop(t0+t,'A4' if a>.03 else 'E5',.16 if a>.03 else .07,0),deep(t0+t+.02,.35 if a>.03 else .1)) for t,a in V.beat_times(s)]
    if k=='strings':
        for t,j,g in V.plucks(s):
            if s['p']['mode']=='tension': j={0:0,1:6,2:2}[[x[0] for x in V.plucks(s)].index(t)]
            n={'tension':['D2','A3','A5'],}.get(s['p']['mode']); pluck(SCALE[j] if not n else {0:'C2',6:'E6',2:'A3'}[j],t0+t,g*(.42 if s['p']['mode'] in('piece','pluck') else .6),(j-3)*.18)
            if n and j==2: cello('A3',t0+t+.3,t0+t+3.5,.5)
    if k=='two': piano('D3',t0+3.4,.7);piano('A3',t0+3.4,.4);piano('E4',t0+4.2,.35)
    if k=='five': [pluck(n,t0+s['cap'][i+1][0]-.1,.42,p) for i,(n,p) in enumerate((('A4',0),('E4',0),('A3',0),('D4',.6),('G4',-.6)))]
    if k=='groove': [wood(t0+.4+1.25*i,.16 if t0+1.25*i<t0+s['cap'][2][0]-.6 else .08,rng.uniform(-.3,.3)) for i in range(int(s['D']/1.25))]
    if k=='pendulum': [deep(t0+(np.pi*i+.3)/1.72,.16) for i in range(int(s['D']*1.72/np.pi))]
t_=lambda k:SS['abcdefghijkl'.index(k)]['t0']; end=T-3.2
def bed(ch,g=1,a=6,br=900):      # chords share the length of the piece
    n=len(ch);L=(end-1)/n
    for i,c in enumerate(ch):
        for z,x in enumerate(c.split()): bow(x,.8+i*L-(2 if i else 0),.8+(i+1)*L,g*(.44,.26,.10,.055)[z],a,6,br)
def scatter(f,notes,t0,t1,gap,g,wide=.4):
    t=t0;i=0
    while t<t1: f(notes[i%len(notes)],t+rng.uniform(0,.25),g*rng.uniform(.8,1.1),rng.uniform(-wide,wide));t+=gap*rng.uniform(.75,1.35);i+=1
if cid=='c02': bed(['G2 D3 A3 E4','C2 G2 E3 B3','A2 E3 G3 D4','D2 A2 E3 B3','F2 C3 G3 A4','D2 A2 E3 E4'],1.05); scatter(piano,['D4','A4','E4','B4','G4','E5','D5','A4','C5','G4'],2.2,end-3,7.5,.34)
if cid=='c03':
    bed(['D2 A2 D3 E4','Bb2 F3 D3 A3','D2 A2 F3 C4','G2 D3 A3 B3','D2 A2 E3 A4'],.8); t=t_('b')
    while t<end-4: deep(t,.20+.05*np.sin(t/9));t+=1.75
    for i,(n,L) in enumerate([('D3',5),('F3',4),('E3',6),('A3',5),('G3',4),('E3',4),('F3',6),('D3',7)]*2):
        t0=t_('c')+i*11.5
        if t0+L<end-3: cello(n,t0,t0+L,.34)
    scatter(piano,['A4','D5','E4','F4','C5'],3,end-4,11,.28)
if cid=='c04':
    bed(['D2 A2 E3','C2 G2 D3','A2 E3 A3','D2 A2 F3 E4'],.7); t=t_('b');k=0; pat=[0,.75,2.0,3.4]
    while t<t_('g')-5: [wood(t+x,.15*(.7+.3*(i==0)),(-.5,.4,-.1,.6)[i],(410,520,330,460)[i]) for i,x in enumerate(pat) if (k+i)%5 and not(t_('c')<t<t_('d') or t_('e')-3<t<t_('f'))];t+=5.6;k+=1
    [breath(t,.5) for t in np.arange(2,end-5,9.5)]; [cello(n,t0,t0+6,.30) for n,t0 in(('A2',t_('d')+2),('C3',t_('d')+11),('D3',t_('f')+1),('A2',t_('h')+1),('F3',t_('h')+9),('E3',t_('i')+4))]
if cid=='c05': bed(['A2 E3 B3 F#4','G2 D3 A3 E4','D2 A2 F#3 E4','A2 E3 A3 B4'],.7,8,1200); scatter(piano,['F#5','A4','E5','B4','D5','A5','E4','F#4','B5','D4'],1.8,end-3,4.6,.30,.95)
if cid=='c06':
    bed(['D2 A2 D3','F2 C3 A3','G2 D3 B3','D2 A2 E3 A3'],.6); M=['D3','A3','D4','E4','A3','D4']
    for a,b in((t_('b'),t_('c')),(t_('d'),t_('e')-1),(t_('f'),end-9)):
        t=a+.5;i=0
        while t<b-1.5: pluck(M[i%6] if (i//6)%3 else ['D3','A3','C4','E4','G3','C4'][i%6],t,.20*(.8+.2*(i%6==0)),.3*np.sin(i));t+=.58;i+=1
    [cello(n,t0,t0+L,.36) for n,t0,L in(('D3',t_('a')+8,5),('A2',t_('c')+1,7),('F3',t_('d')+3,5),('G3',t_('f')+4,5),('E3',t_('f')+12,5),('D3',t_('g')+4,8))]
if cid=='c07':
    bed(['G2 D3 A3','E2 B2 G3','C2 G2 E3 B3','D2 A2 E3 A3'],.7); t=t_('d');i=0; g=[.62,.62,.93,.62,.93]
    while t<t_('g')-2: wood(t,.13,(-.7,.7)[i%2],(360,440)[i%2]);t+=g[i%5];i+=1
    scatter(piano,['D4','G4','B4','A4','E4'],4,end-4,8,.30); [cello(n,t0,t0+5,.28) for n,t0 in(('G2',t_('d')+3),('B2',t_('e')+2),('E3',t_('f')+2),('D3',t_('f')+10),('A2',t_('g')+6))]
if cid=='c08':
    bed(['D2 A2 E3','Bb2 F3 C4','G2 D3 A3','D2 A2 E3 B3'],.65); M=['D4','E4','A4','G4','C5'];t=t_('b');c=0
    while t<end-6:
        o=np.roll(M,c) if c%2 else M[::-1] if c%3==0 else M
        for i,n in enumerate(o[:3+c%3]): (piano if c%2 else pluck)(n,t+i*(.42+.06*(c%4)),.26,.3*(-1)**i)
        t+=4.6+.4*(c%3);c+=1
if cid=='c09':
    bed(['D2 A2 E3','C2 G2 E3','A2 E3 B3','D2 A2 E3 G3'],.6); t=t_('b')+7
    [cello(n,t0,t0+L,.42) for n,t0,L in(('D2',t_('c')+7,7),('A2',t_('c')+11,8),('D3',t_('e')+2,6),('E3',t_('e')+9,7))]; scatter(piano,['A4','E5','D5','G4'],t_('e'),end-3,4.2,.30)
if cid=='c10':
    bow('D2',.8,t_('e'),.42);bow('A2',5,t_('c')+8,.24);bow('E4',4,t_('b')+4,.05);bow('G2',t_('c'),t_('d'),.2);scatter(piano,['D5','A4','E4','G4','B4','D4','A4'],2,t_('d')+8,5,.32); e=SS[4];QT=[e['t0']+c[0] for c in e['cap']];QT=QT[:2]+[QT[1]+6]+QT[2:];q=lambda i:QT[i]
    bow('D2',q(0),q(5)+9,.62,8,9);bow('Eb3',q(1)+2,q(5)+2,.15,9,8,1400);bow('A2',q(1),q(4),.3);bow('Bb2',q(3),q(5)+3,.28,7,7);bow('C2',q(4),q(6)+5,.4,8,7)
    t=q(1)+1;g=2.4
    while t<q(5): deep(t,.30+.25*(2.4-g));g=max(.95,g*.93);t+=g
    [cello(n,t0,t0+L,.5) for n,t0,L in(('D3',q(2)-.5,4),('Eb3',q(3)-.2,5),('D3',q(4)-.2,6),('A2',q(5)+.5,5))];deep(q(6)+.4,1.1);piano('D2',q(6)+.4,1.0)
P=sosfilt(butter(1,2300,'low',fs=SR,output='sos'),P,axis=0);Q=sosfilt(butter(1,3000,'low',fs=SR,output='sos'),Q,axis=0)
L=int(5*SR);ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/SR*1.35)[:,None];ir=sosfilt(butter(2,[160,3800],'band',fs=SR,output='sos'),ir,axis=0);ir[:int(.022*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
send=P+PAD*.6+D*1.5+Q*.9+PC*.7;wet=np.stack([fftconvolve(send[:,k],ir[:,k])[:N] for k in(0,1)],1)
mix=sosfiltfilt(butter(2,32,'high',fs=SR,output='sos'),P+PAD+Q+D+PC+wet*.34,axis=0)[:int(T*SR)];f=int(2.8*SR);mix[-f:]*=np.linspace(1,0,f)[:,None]**1.5
wavfile.write(cid+'_m.wav',SR,(mix/np.abs(mix).max()*.85).astype(np.float32))
subprocess.run(['ffmpeg','-v','error','-y','-i',cid+'.wav','-i',cid+'_m.wav','-filter_complex',f"[0:a]aresample=48000,highpass=f=70,aformat=channel_layouts=stereo,volume=1.7,apad,asplit[v][k];[1:a]loudnorm=I=-22:TP=-4:LRA=14,aresample=48000[m];[m][k]sidechaincompress=threshold=0.03:ratio=3.5:attack=150:release=900[d];[d][v]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.8:level=0,loudnorm=I=-16:TP=-1.5:LRA=14,aresample=48000[a]",'-map','[a]','-t',str(T),cid+'_x.wav'],check=True)
e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',cid+'_x.wav','-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr
print(cid,round(T,1),[l.strip() for l in e.splitlines() if 'I:' in l or 'Peak:' in l or 'LRA:' in l],flush=True)
