# nine pieces for Water, one for each part; every picture event (drop, step, string) has its own sound at the same moment
import sys,subprocess,json,numpy as np
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve
from scipy.io import wavfile
cid=sys.argv[1]; sys.argv=['x']
import film2 as F, vis2 as V
SR=48000; ci,title,SS=F.load(cid); T=SS[-1]['t0']+SS[-1]['D']; N=int(SR*(T+7)); rng=np.random.default_rng(240+ci)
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
import vis1,vis2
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
    if k in('mountain','path','fog') and cid!='x': wind(t0-1,t0+D_+1,.55)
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
    if k=='still' and p.get('stone') and 1: bell(t0+1.2,.5,0,146.8)
    if k=='gap': cello('D3',t0+c[1][0]-.5,t0+c[1][0]+4,.45,.6);cello('Eb3',t0+c[2][0]-.3,t0+c[2][0]+4,.40,-.6)
    if k=='shadow' and p['n']>1:
        for i in range(p['n']): piano(('D4','A4','F4','E4','C5')[i],t0+2.5+i*2.1,.30*(1-.1*i),(i-2)*.3)
    if k=='page' and s is not SS[0]: hiss(t0+1.5,1.2,.10)
    if k=='point': tc=next((a for a,b,x in c if x.startswith('The brush')),.8)+2.2; hiss(t0+tc-.1,.5,.35); bell(t0+tc,1.0,0,146.8); deep(t0+tc,.5); piano('D2',t0+tc,.6)

def anvil(t,g,p=0,f=620):      # iron on iron, far away
    q=np.arange(int(3*SR))/SR;x=sum(a*np.sin(2*np.pi*f*r*q+i)*np.exp(-q*d) for i,(a,r,d) in enumerate(((1,1,2.6),(.7,2.32,3.6),(.5,3.87,5),(.3,5.6,8),(.2,7.9,12))))*np.clip(q/.001,0,1)+rng.normal(size=len(q))*np.exp(-q*260)*.5; add(P,t,x*.10,g,p); deep(t,g*.9,p,64)
for s in SS:
    t0=s['t0'];k=s['kind'];D_=s['D'];p=s['p'];c=s['cap']
    if k=='forge' and not p.get('cold'): [anvil(t0+t,.62 if i%2==0 else .5,(-.25,.2)[i%2],(620,655)[i%2]) for i,t in enumerate(vis2.blows(s))]
    if k=='whet':
        h=np.pi/1.45; [hiss(t0+(i-.5)*h+.12,h*.86,.30 if i%2 else .22,(-.2,.2)[i%2],1500,6800) for i in range(1,int((D_-.6)/h))]
    if k=='lift' and p['b']>.1: [drop(t0+t,rng.choice(['D5','A5','E5','F#5']),.05,rng.uniform(-.7,.7)) for t in np.arange(2,D_-2,2.3)]
    if k=='lift' and p['b']<=.1: deep(t0+1.0,.6,0,44)
    if k=='wall':
        t=1.0
        while t<D_*.78: wood(t0+t,.13,rng.uniform(-.5,.5),(300,330)[int(t*3)%2]); t+=.95-.62*min(1,t/(D_*.72))
        bell(t0+D_*.82,.7,.2,220)
    if k=='sheets': [hiss(t0+1.5+i*3.4,.7,.12,(-.5,.5)[i%2],1400,6000) for i in range(int((D_-3)/3.4))]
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
def cl(*z): [cello(n,t,t+L,.36) for n,t,L in z]
if cid=='c01':       # one brush, one note; then the valley opens
    bow('D2',.3,end,.40,9,8);bow('A2',t_('b'),end,.24);bow('F3',t_('c'),end,.11);bow('C4',t_('d'),end,.06)
    for i,t in enumerate(vis1.stroke_t(SS[0])):
        if 0<t<SS[0]['D']-1: piano(('D4','D4','F4','D4','A4')[i%5],SS[0]['t0']+t+.1,.36)
    cl(('D3',t_('b')+5,6),('F3',t_('c')+4,7),('G3',t_('d')+2,6),('A3',t_('e')+2,7));motif(['D4','A4','F4','C5','D5'],t_('e')+6.5,1.4,.40);bell(t_('e')+6,.6,0,146.8)
if cid=='c02':       # walking: a bass that takes one step at a time
    bed(['D2 A2 F3','C2 G2 E3','Bb2 F3 D4','G2 D3 Bb3','A2 E3 C4','D2 A2 F3 C4'],.62);W_=['D3','F3','G3','A3','C4','A3','G3','E3'];t=3.;i=0
    while t<end-5: piano(W_[i%8],t,.20*(1.2 if i%8==0 else 1),(-.25,.25)[i%2]);piano(('A4','C5','D5','F5')[(i//8)%4],t+.85,.17,.4) if i%8==5 else None;t+=1.7;i+=1
    cl(('F3',t_('c')+5,7),('D3',t_('d')+4,6),('E3',t_('e')+5,7),('A2',t_('f')+3,6))
if cid=='c03':       # time in thousands: a clock of plucks, low iron
    bed(['D2 A2 E3','D2 G2 D3','C2 G2 E3','A2 E3 B3','D2 A2 E3 B3'],.70,8,800);cl(('D3',t_('b')+3,7),('E3',t_('c')+9,7),('D3',t_('d')+5,7),('A2',t_('e')+4,6),('G3',t_('f')+5,7),('E3',t_('g')+4,7));scatter(piano,['E4','B4','D5','A4','G4'],t_('e'),end-3,6.2,.27)
if cid=='c04':       # heavy, then light: the line climbs from the cellar to the roof
    bow('C2',.4,t_('c'),.36,8,8);bow('G2',t_('b'),t_('e'),.26,8,8);bow('C2',t_('d'),end,.24);bow('E3',t_('d'),end,.13);bow('B3',t_('e'),end,.08);Z=['C2','G2','C3','E3','G3','B3','D4','E4','G4','B4','D5','E5','G5'];n=int((end-8)/3.1)
    for i in range(n): z=min(12,int(13*i/n));piano(Z[z],4+i*3.1+rng.uniform(0,.2),.44-.016*z,rng.uniform(-.3,.3));piano(Z[min(12,z+2)],4+i*3.1+1.2,.15,.3) if i%2 and z>2 else None
    cl(('C3',t_('c')+3,7),('E3',t_('d')+6,7),('G3',t_('e')+5,8),('B3',t_('f')+2,6))
if cid=='c05':       # two voices, the second always one step behind the first
    bed(['A2 E3 C4','F2 C3 A3','D2 A2 F3 E4','E2 B2 G3 D4','A2 E3 B3'],.72);M=['A4','C5','B4','E5','D5','A4','G4','E4'];t=4.;i=0
    while t<end-6: piano(M[i%8],t,.26,-.5);piano(M[i%8],t+1.6,.15,.55);t+=4.1*(1 if i%4<3 else 1.6);i+=1
    cl(('E3',t_('b')+5,6),('C3',t_('c')+6,8),('A2',t_('d')+4,6),('E3',t_('e')+4,7))
if cid=='c06':       # evening in the workshop
    bed(['G2 D3 B3','E2 B2 G3','C2 G2 E3 B3','D2 A2 F#3','G2 D3 B3 A4'],.72);scatter(pluck,['G4','D4','B4','A4','E4','D5','F#4'],3,end-4,4.4,.34);cl(('B2',t_('b')+5,7),('G3',t_('c')+6,7),('E3',t_('d')+7,8),('D3',t_('e')+5,7),('G2',t_('f')+4,7))
if cid=='c07':       # a pattern gets tighter, stops, and air comes in
    bow('E2',.4,t_('b'),.36,6,3,600);bow('F2',4,t_('b')-3,.18,8,3,600);t=2.5;i=0
    while t<t_('a')+SS[0]['D']*.76: pluck(('E3','F3','E3','B3')[i%4],t,.20,(-.3,.3)[i%2]);t+=1.5-1.0*min(1,t/(SS[0]['D']*.75));i+=1
    bow('C3',t_('b'),t_('d'),.22);bow('G3',t_('b'),t_('e'),.13);bow('A2',t_('c')+4,end,.24);bow('E3',t_('d'),end,.15);bow('B3',t_('e'),end,.07);cl(('E3',t_('b')+5,6),('G3',t_('c')+6,7),('A3',t_('d')+4,6),('E3',t_('f')+4,7));scatter(piano,['E5','B4','G4','D5','A4'],t_('b')+2,end-3,6.0,.26,.7)
if cid=='c08':       # almost nothing; one note arrives late
    bow('A2',.5,t_('c'),.26,10,9,600);bow('E2',t_('b'),t_('e'),.24,9,9,600);bow('D3',t_('d'),end,.16);bow('F#3',t_('e'),end,.12);bow('D2',t_('d'),end,.28);piano('A3',9,.28);piano('A3',24,.24);cl(('A2',t_('b')+5,7),('E3',t_('c')+4,7),('D3',t_('e')+3,7));motif(['D4','F#4','A4','E5','D5'],t_('f')+1.5,2.6,.30)
if cid=='c09':       # the first note again, now with all the others under it
    bed(['D2 A2 F3 C4','Bb2 F3 D4 A4','G2 D3 A3 F4','D2 A2 E3 F4'],.85);scatter(piano,['D4','F4','A4','D4','C5','D5','A4','E5'],2.5,end-14,5.0,.32);cl(('D3',t_('b')+3,7),('F3',t_('c')+3,7),('G3',t_('c')+12,6),('A3',t_('e')+3,8));motif(['D4','A4','F4','C5','D5'],SS[-1]['t0']+SS[-1]['cap'][-1][0]+.3,1.4,.42);bell(SS[-1]['t0']+SS[-1]['cap'][-1][0]-.3,.6,0,146.8)
P=sosfilt(butter(1,2300,'low',fs=SR,output='sos'),P,axis=0);Q=sosfilt(butter(1,3000,'low',fs=SR,output='sos'),Q,axis=0)
L=int(5*SR);ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/SR*1.35)[:,None];ir=sosfilt(butter(2,[160,3800],'band',fs=SR,output='sos'),ir,axis=0);ir[:int(.022*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
send=P+PAD*.6+D*1.5+Q*.9+PC*.7;wet=np.stack([fftconvolve(send[:,k],ir[:,k])[:N] for k in(0,1)],1)
mix=sosfiltfilt(butter(2,32,'high',fs=SR,output='sos'),P+PAD+Q+D+PC+wet*.34,axis=0)[:int(T*SR)];f=int(2.8*SR);mix[-f:]*=np.linspace(1,0,f)[:,None]**1.5
wavfile.write(cid+'_m.wav',SR,(mix/np.abs(mix).max()*.85).astype(np.float32))
subprocess.run(['ffmpeg','-v','error','-y','-i',cid+'.wav','-i',cid+'_m.wav','-filter_complex',f"[0:a]aresample=48000,highpass=f=70,aformat=channel_layouts=stereo,volume=1.7,apad,asplit[v][k];[1:a]loudnorm=I=-22:TP=-4:LRA=14,aresample=48000[m];[m][k]sidechaincompress=threshold=0.03:ratio=3.5:attack=150:release=900[d];[d][v]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.8:level=0,loudnorm=I=-16:TP=-1.5:LRA=14,aresample=48000[a]",'-map','[a]','-t',str(T),cid+'_x.wav'],check=True)
e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',cid+'_x.wav','-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr
print(cid,round(T,1),[l.strip() for l in e.splitlines() if 'I:' in l or 'Peak:' in l or 'LRA:' in l],flush=True)
