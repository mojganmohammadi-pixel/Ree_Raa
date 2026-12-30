# nine pieces for Water, one for each part; every picture event (drop, step, string) has its own sound at the same moment
import sys,subprocess,json,numpy as np
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve
from scipy.io import wavfile
cid=sys.argv[1]; sys.argv=['x']
import film1 as F, vis1 as V
SR=48000; ci,title,SS=F.load(cid); T=SS[-1]['t0']+SS[-1]['D']; N=int(SR*(T+7)); rng=np.random.default_rng(140+ci)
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
import vis1
def bell(t,g,p=0,f=196):       # a small singing bowl
    q=np.arange(int(7*SR))/SR;x=sum(a*np.sin(2*np.pi*f*r*q+i)*np.exp(-q*d)*(1+.12*np.sin(2*np.pi*(1.1+.4*i)*q)) for i,(a,r,d) in enumerate(((1,1,.55),(.55,2.71,.9),(.28,5.1,1.7),(.1,8.2,3))))*np.clip(q/.006,0,1); add(P,t,x*.16,g,p)
def hiss(t,L,g,p=0,lo=900,hi=5200):    # brush on paper
    q=np.arange(int(L*SR))/SR;x=sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),rng.normal(size=len(q)))*np.sin(np.pi*np.clip(q/L,0,1))**.7*(.7+.3*np.sin(q*31+4*np.sin(q*7))); add(PC,t,x*.12,g,p)
def wind(t0,t1,g):
    a=max(0,t0);b=min(N/SR,t1);n=int((b-a)*SR)
    if n<=SR: return
    q=np.arange(n)/SR;z=rng.normal(size=(n,2));x=sosfilt(butter(1,[160,620],'band',fs=SR,output='sos'),z,axis=0)*(.6+.4*np.sin(q*.37+1)*np.sin(q*.13))[:,None];e=np.clip(q/4,0,1)*np.clip((b-a-q)/4,0,1);add(PC,a,x*e[:,None]*.13,g)
PENT=['D4','E4','G4','A4','C5','D5','E5','G5','A5']
for s in SS:
    t0=s['t0'];k=s['kind'];D_=s['D'];c=s['cap'];p=s['p']
    if k in('mountain','path','fog'): wind(t0-1,t0+D_+1,.55)
    if k=='cave': [drop(t0+2+i*4.7+rng.uniform(0,1),('A5','D6','E6')[i%3],.07,rng.uniform(-.6,.6)) for i in range(int((D_-3)/4.7))]
    if k=='marks':
        TM=vis1.marks_times(s);TM=TM[(TM>0)&(TM<D_-.5)]
        if len(TM)<100: [wood(t0+t,.10+.06*(i%4==0),rng.uniform(-.7,.7),(410,455,380,520)[i%4]) for i,t in enumerate(TM)]
        else: [pluck(PENT[rng.integers(0,9)],t0+t,.045,rng.uniform(-.9,.9)) for t in np.arange(1,D_-2,.42)]
    if k=='stroke':
        r=p['rate']; [hiss(t0+t,min(1.5,.8/r)+.15,.55 if r<1 else .28,-.2+.02*i) for i,t in enumerate(vis1.stroke_t(s)) if 0<t<D_-1]
    if k=='branch': hiss(t0+.3,9,.22);piano('E6',t0+11,.35,.2);piano('B5',t0+11.6,.22,.3)
    if k=='nine':
        n=p.get('n',9); [(wood(t0+(c[0][0]+1+i*.62 if n==9 else 1+i*.45)+.55,.16,(i%7-3)*.2,250+13*(i*5%7)),deep(t0+(c[0][0]+1+i*.62 if n==9 else 1+i*.45)+.55,.10)) for i in range(n)]
        if n==9: bell(t0+c[-1][0]-.6,.8,.3,293.7)
    if k=='still' and p.get('stone'): bell(t0+1.2,.5,0,146.8)
    if k=='gap': cello('D3',t0+c[1][0]-.5,t0+c[1][0]+4,.45,.6);cello('Eb3',t0+c[2][0]-.3,t0+c[2][0]+4,.40,-.6)
    if k=='shadow' and p['n']>1:
        for i in range(p['n']): piano(('D4','A4','F4','E4','C5')[i],t0+2.5+i*2.1,.30*(1-.1*i),(i-2)*.3)
    if k=='page' and s is not SS[0]: hiss(t0+1.5,1.2,.10)
    if k=='point': tc=next(a for a,b,x in c if x.startswith('The brush'))+2.2; hiss(t0+tc-.1,.5,.35); bell(t0+tc,1.0,0,146.8); deep(t0+tc,.5); piano('D2',t0+tc,.6)
t_=lambda k:SS['abcdefghijkl'.index(k)]['t0']; end=T-3.2
def bed(ch,g=1,a=6,br=900):      # chords share the length of the piece
    n=len(ch);L=(end-1)/n
    for i,c in enumerate(ch):
        for z,x in enumerate(c.split()): bow(x,.8+i*L-(2 if i else 0),.8+(i+1)*L,g*(.44,.26,.10,.055)[z],a,6,br)
def scatter(f,notes,t0,t1,gap,g,wide=.4):
    t=t0;i=0
    while t<t1: f(notes[i%len(notes)],t+rng.uniform(0,.25),g*rng.uniform(.8,1.1),rng.uniform(-wide,wide));t+=gap*rng.uniform(.75,1.35);i+=1
def motif(notes,t,step,g,f=piano,wide=.3):
    for i,n in enumerate(notes): f(n,t+i*step+rng.uniform(0,.05),g*(1-.05*i),rng.uniform(-wide,wide))
if cid=='c01':
    bow('D2',.3,end,.42,9,8);bow('A2',t_('b'),end,.24);bow('E3',t_('d'),end,.12);bow('G3',t_('e'),t_('h'),.09);bow('D3',t_('f'),end,.12);scatter(piano,['D4','A4','E4','D5','G4','B4','A4'],3,t_('h')-2,8.5,.34);[cello(n,t0,t0+L,.36) for n,t0,L in(('D3',t_('d')+17,6),('A2',t_('e')+7,6),('E3',t_('f')+8,5),('D3',t_('h')+4,7))];motif(['D4','A4','E5','D5'],t_('h')+7.0,1.5,.42);bell(t_('h')+6.4,.6,0,146.8)
if cid=='c02':
    bed(['D2 A2 F3 C4','Bb2 F3 D3 A3','G2 D3 Bb3 F4','A2 E3 C4 G4','D2 A2 E3 F4'],.75);M=['A4','D5','C5','F4']
    for i,t in enumerate(np.arange(4,end-6,13.5)): motif([M[(j+i)%4] if i%2 else M[j] for j in range(4-(i%3==2))],t,(1.1,1.4,.9)[i%3],.26)
    [cello(n,t0,t0+5,.32) for n,t0 in(('F3',t_('c')+3),('D3',t_('d')+9),('A2',t_('e')+4),('G3',t_('f')+11),('F3',t_('f')+20))]
if cid=='c03':
    bed(['D2 A2 D3','C2 G2 D3','D2 A2 E3','F2 C3 G3','D2 A2 D3 A3'],.62);t=t_('b')+.5;i=0
    while t<t_('g'):
        if not(t_('d')-.5<t<t_('e')-.3): wood(t,.075*(1.5 if i%8==0 else 1),(-.4,.4)[i%2],(300,340,300,390)[i%4]);deep(t,.13) if i%8==0 else None
        t+=.62;i+=1
    [cello(n,t0,t0+L,.34) for n,t0,L in(('D3',t_('d')+2,7),('Eb3',t_('d')+10,6),('A2',t_('f')+3,6),('D3',t_('f')+14,6),('E3',t_('h')+3,6),('D3',t_('i')+6,7))];scatter(piano,['D4','A4','F4','G4','E4'],t_('g'),end-3,6.5,.30)
if cid=='c04':
    bow('D2',.5,t_('c'),.30,9,9);bow('A2',t_('c'),t_('e'),.24,8,8);bow('D2',t_('d'),end,.30,8,8);bow('E3',t_('e'),end,.12);bow('F#3',t_('f'),end,.10);[cello(n,t0,t0+L,.46) for n,t0,L in(('A2',5.5,13),('G3',t_('b')+5,7),('F3',t_('c')+6,8),('E3',t_('e')+8,8),('F#3',t_('f')+6,9),('D3',t_('g')+.8,9))];scatter(piano,['A5','E5','D5','F#5'],t_('e'),end-3,9,.20)
if cid=='c05':
    bed(['G2 D3 A3','E2 B2 G3 D4','C2 G2 E3 B3','D2 A2 F#3 E4','G2 D3 B3 A4'],.65);M=['G4','D5','A4','B4','E5','D5'];t=t_('b');i=0       # a pattern that changes very slowly
    while t<end-5: n=M[i%6] if (i//24)%2==0 else ['G4','D5','A4','C5','E5','B4'][i%6];(piano if i%3 else pluck)(n,t,.17*(1.25 if i%6==0 else .9),.45*np.sin(i*.9));t+=.86;i+=1
    [cello(n,t0,t0+L,.36) for n,t0,L in(('G2',t_('c')+3,7),('E3',t_('d')+6,6),('C3',t_('e')+4,8),('D3',t_('f')+9,6),('B2',t_('g')+3,6),('G3',t_('g')+11,7))]
if cid=='c06':
    bow('E2',.6,t_('c'),.30,8,8);bow('B2',t_('b'),t_('d'),.18);bow('A2',t_('c'),t_('e'),.26);bow('E3',t_('d'),t_('f'),.12);bow('E2',t_('e'),end,.26,8,8);t=2.6;i=0;QN=['E4','B4','A4','G4','D5','B4','E5','A4','F#4','B3']
    while t<t_('f')+6:
        pluck(QN[i%10],t,.36,.35*np.sin(i*1.7)); pluck(QN[(i+3)%10],t+.55,.18,-.2) if i%3==1 else None; t+=rng.uniform(3.6,5.6);i+=1
    [cello(n,t0,t0+L,.30) for n,t0,L in(('E3',t_('a')+14,7),('B2',t_('c')+7,7),('G3',t_('e')+6,6))]
if cid=='c07':
    bed(['D2 A2 E3 B3','F2 C3 G3 D4','C2 G2 D3 A3','E2 B2 F#3 D4','D2 A2 E3 A4'],.85,9,1300);scatter(piano,['E5','B5','A5','D5','F#5','A4'],t_('b'),end-3,6.8,.24,.9);[cello(n,t0,t0+6,.28) for n,t0 in(('A3',t_('b')+10),('G3',t_('c')+12),('E3',t_('d')+7),('D3',t_('f')+4),('A2',t_('f')+18))]
if cid=='c08':
    bed(['D2 A2 F#3 A3','B2 F#3 D3 A3','G2 D3 B3 E4','E2 B2 G3 D4','A2 E3 C4 G4' if 0 else 'A2 E3 B3 D4','D2 A2 F#3 E4'],.9);scatter(piano,['D4','A4','E5','D5','F#4','B4','A4','E4'],2.2,end-3,5.2,.32);[cello(n,t0,t0+L,.40) for n,t0,L in(('F#3',t_('b')+4,6),('D3',t_('b')+13,6),('B2',t_('c')+8,7),('E3',t_('d')+5,7),('A3',t_('f')+4,6),('G3',t_('f')+11,5),('F#3',t_('f')+17,8))]
if cid=='c09':
    bow('D2',.5,end,.40,8,8);bow('A2',t_('b')+3,end,.22);bow('D3',t_('c'),end,.14);bow('E3',t_('d'),end,.12);bow('A3',t_('d')+4,end,.08);[cello(n,t0,t0+L,.38) for n,t0,L in(('A2',6,8),('D3',t_('c')+3,7),('E3',t_('c')+11,6),('A3',t_('d')+7,8))];motif(['D4','A4','E5','D5'],SS[-1]['t0']+SS[-1]['cap'][-1][0]+.3,1.5,.42);bell(SS[-1]['t0']+SS[-1]['cap'][-1][0]-.3,.6,0,146.8)
P=sosfilt(butter(1,2300,'low',fs=SR,output='sos'),P,axis=0);Q=sosfilt(butter(1,3000,'low',fs=SR,output='sos'),Q,axis=0)
L=int(5*SR);ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/SR*1.35)[:,None];ir=sosfilt(butter(2,[160,3800],'band',fs=SR,output='sos'),ir,axis=0);ir[:int(.022*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
send=P+PAD*.6+D*1.5+Q*.9+PC*.7;wet=np.stack([fftconvolve(send[:,k],ir[:,k])[:N] for k in(0,1)],1)
mix=sosfiltfilt(butter(2,32,'high',fs=SR,output='sos'),P+PAD+Q+D+PC+wet*.34,axis=0)[:int(T*SR)];f=int(2.8*SR);mix[-f:]*=np.linspace(1,0,f)[:,None]**1.5
wavfile.write(cid+'_m.wav',SR,(mix/np.abs(mix).max()*.85).astype(np.float32))
subprocess.run(['ffmpeg','-v','error','-y','-i',cid+'.wav','-i',cid+'_m.wav','-filter_complex',f"[0:a]aresample=48000,highpass=f=70,aformat=channel_layouts=stereo,volume=1.7,apad,asplit[v][k];[1:a]loudnorm=I=-22:TP=-4:LRA=14,aresample=48000[m];[m][k]sidechaincompress=threshold=0.03:ratio=3.5:attack=150:release=900[d];[d][v]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.8:level=0,loudnorm=I=-16:TP=-1.5:LRA=14,aresample=48000[a]",'-map','[a]','-t',str(T),cid+'_x.wav'],check=True)
e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',cid+'_x.wav','-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr
print(cid,round(T,1),[l.strip() for l in e.splitlines() if 'I:' in l or 'Peak:' in l or 'LRA:' in l],flush=True)
