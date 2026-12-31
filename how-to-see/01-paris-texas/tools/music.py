import json,numpy as np,soundfile as sf
from scipy.signal import fftconvolve,butter,sosfilt
SR=48000; M=json.load(open('meta.json')); TT=M[-1]['start']+M[-1]['frames']/24; N=int(TT*SR)+SR*6; K={m['key']:m for m in M}
r=np.random.RandomState(11)
def filt(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
G=np.zeros((N,2),np.float32); PAD=np.zeros((N,2),np.float32)
f=lambda n:311.127*2**(n/12)   # semitones from E flat 4
def slide(t0,notes,amp=.5,pan=0,vib=.28,bright=1.,buf=None,dec=1.):
    "notes: [(start,semitone,glide seconds)] on one string; last value is total length"
    L=notes[-1]; ns=notes[:-1]; n=int(L*SR); t=np.arange(n)/SR; p=np.full(n,float(ns[0][1]))
    for (s,k,g),(s0,k0,_) in zip(ns[1:],ns[:-1]): u=np.clip((t-s)/max(g,.01),0,1); p+=(k-k0)*(u*u*(3-2*u))
    last=np.zeros(n); 
    for s,k,g in ns: last=np.where(t>=s+g,t-s-g,last)
    p+=vib*np.clip((last-.25)/.8,0,1)*np.sin(2*np.pi*5.1*t+r.rand()*6)
    fr=f(p); ph=2*np.pi*np.cumsum(fr)/SR; y=np.zeros(n)
    for h in range(1,22):
        a=abs(np.sin(h*np.pi*.17))/h**(1.05/bright); d=(.42+.17*h**1.1)*dec; hf=h*np.sqrt(1+.00012*h*h)
        if fr.max()*h>15000: break
        y+=a*np.exp(-t*d)*np.sin(ph*hf+r.rand()*.5)
    y*=1-np.exp(-t*420); pk=np.exp(-t*160)*r.randn(n)*.22; y+=filt(pk,900,5200)
    gl=np.abs(np.gradient(p))*SR; y+=filt(r.randn(n),1500,5200)*np.clip(gl/60,0,1)*.028*np.exp(-t*.5)
    y=y+.5*filt(y,90,240)+.25*filt(y,380,620); y*=np.clip((L-t)/.5,0,1)*amp*.34; i=int(t0*SR)
    if i<0 or i+n>N: return
    b=G if buf is None else buf; th=(pan+1)*np.pi/4; b[i:i+n,0]+=y*np.cos(th); b[i:i+n,1]+=y*np.sin(th)
def low(t0,k,amp=.4,L=6.): slide(t0,[(0,k,0),L],amp,-.12,0,.72,dec=.7)
def pad(t0,L,ks,amp=.1,cut=900):
    n=int(L*SR); t=np.arange(n)/SR; e=np.sin(np.pi*np.clip(t/L,0,1))**.8
    for c in(0,1):
        y=np.zeros(n)
        for k in ks:
            for d in(-.05,.0,.06): ph=2*np.pi*f(k+d+.02*c)*t+r.rand()*6; y+=sum(np.sin(ph*h)/h**1.7*np.exp(-f(k)*h/cut) for h in range(1,8))
        i=int(t0*SR); m=min(n,N-i); PAD[i:i+m,c]+=(y*e*amp/len(ks))[:m]
# --- phrases (semitones from E flat 4)
def motif(t,a=.6): # the signature: a slow rise into the tonic, then a fall
    low(t,-24,a*.75,7); slide(t+.25,[(0,-5,0),(.55,-2,.22),(1.15,0,.35),(2.5,-2,.18),(2.9,-5,.5),5.6],a,.12)
PH=[lambda t,a:slide(t,[(0,-2,0),(.12,0,.3),(1.6,-2,.2),(2.0,-5,.35),4.6],a,.15),
    lambda t,a:slide(t,[(0,2,0),(.15,4,.35),(1.4,3,.25),(1.9,0,.4),4.8],a,.2),
    lambda t,a:slide(t,[(0,-5,0),(.7,-7,.2),(1.0,-5,.25),(2.0,-9,.5),4.6],a,.05),
    lambda t,a:(slide(t,[(0,5,0),(.1,7,.4),(1.9,4,.6),5.0],a*.8,.22)),
    lambda t,a:slide(t,[(0,-12,0),(.3,-9,.3),(1.2,-8,.15),(2.0,-12,.5),5.],a,-.1),
    lambda t,a:slide(t,[(0,0,0),(.8,-2,.15),(1.05,-5,.15),(1.3,-8,.4),(2.4,-12,.7),5.4],a,.1)]
MIN=[lambda t,a:slide(t,[(0,-1,0),(.2,0,.4),(1.9,-1,.5),4.8],a,.15),lambda t,a:slide(t,[(0,-5,0),(.8,-4,.3),(1.8,-5,.4),(2.6,-9,.5),5.4],a,.1),lambda t,a:slide(t,[(0,3,0),(.9,1,.5),(2.2,0,.4),5.2],a,.18)]
quiet={'nomusic','T6','story','ran','turn','faces','voice','levinas','string'}
les='0'; last=-1
for m in M:
    k,s,d=m['key'],m['start'],m['frames']/24
    if k[0]=='L' and k[1:].isdigit():
        les=k[1:]; motif(s+.1,.62) if k!='L9' else (low(s+.1,-24,.5,7),MIN[0](s+.3,.6)); pad(s-1,8,[-24,-12,-5],.09); continue
    if k in quiet: continue
    if k=='open': pad(s,d+2,[-24,-17],.09,500); low(s+.3,-24,.3,8); slide(s+9.5,[(0,-5,0),(.8,-2,.5),(2.2,0,.6),6.],.35,.1); continue
    if k=='title': motif(s+.2,.85); pad(s,d+2,[-24,-12,-5,-1 if 0 else 4],.12); slide(s+4.6,[(0,5,0),(.1,7,.4),(1.3,4,.5),(2.2,0,.6),5.],.5,.2); continue
    if k=='end': motif(s+.2,.8); pad(s,d+1,[-24,-12,-5,4],.13); slide(s+5,[(0,2,0),(.1,4,.4),(1.6,0,.7),5.5],.6,.2); low(s+7,-24,.5,6); slide(s+8.6,[(0,-5,0),(.8,-2,.3),(1.7,0,.6),4.2],.55,.1); continue
    bank=MIN if les in('9',) else PH+([MIN[1]] if les=='8' else []); gap={'5':8.,'8':11.,'9':10.,'10':8.5}.get(les,9.); A={'8':.3,'9':.34}.get(les,.4)
    t=s+(.5 if k[0]!='T' else .2)+r.rand()
    while t<s+d-2.5:
        j=r.randint(len(bank)); j=(j+1)%len(bank) if j==last else j; last=j; bank[j](t+r.rand()*.4,A); 
        if r.rand()<.7: low(t-.2 if t>.2 else t,-24 if r.rand()<.6 else (-17 if r.rand()<.6 else -19),A*.8,6)
        t+=gap*(.8+.5*r.rand())
    P={'2':[-24,-12],'3':[-17,-12,-8],'4':[-24,-17,-12],'5':[-12,-8,-5,0],'6':[-24,-12],'7':[-19,-12,-8,-3],'8':[-24,-23.9],'9':[-24,-17,-9],'10':[-24,-12,-5,-1]}.get(les,[-24,-12,-5])
    if d>9: pad(s+.5,d-.5,P,.075)
# lesson 6: the string you can really hear
m=K['string']; c=[(a+m['start'],b+m['start']) for a,b,_ in m['caps']]
low(c[0][1]+.4,-24,1.,5); slide(c[1][1]+.25,[(0,-5,0),(.5,0,.9),4.],.95,.05)
for i,k in enumerate((-12,-10,-8,-7,-5)): 
    ln=c[2][0]+.6+i*.42; slide(ln,[(0,k,0),.8],.34,.1,0)
slide(c[2][1]+.3,[(0,-12,0),(.3,0,1.7),4.6],.95,.05); slide(c[3][1]+.2,[(0,-3,0),(.2,-1.2,.5),(1.0,0,.5),4.],.8,.1); low(c[3][1]+.1,-24,.6,5)
m=K['eflat']; e=m['start']+m['caps'][3][1]; motif(e+.2,.75)
for a,b,_ in [K['cooder']['caps'][2]]: slide(K['cooder']['start']+b+.05,[(0,-5,0),(.4,-2,.4),3.2],.5,.1)
m=K['roof']; pad(m['start'],m['frames']/24+K['tape']['frames']/24,[-24,-12,-8,-5,2],.09)
# very low room tone in the booth
s0=K['story']['start']; s1=K['T8']['start']; pad(s0,s1-s0,[-36,-24],.05,300)
env=np.sqrt(np.convolve((G**2).mean(1),np.ones(2000)/2000,'same'))[::SR//24]; env/=np.percentile(env[env>1e-4],98); np.save('gtr_env.npy',np.clip(env,0,1.2))
def rev(x,T,seed,wet):
    q=np.random.RandomState(seed); n=int(T*SR); t=np.arange(n)/SR; o=np.zeros_like(x)
    for c in(0,1): ir=q.randn(n)*np.exp(-t*6.9/T)*(1-np.exp(-t*60)); ir=filt(ir,180,4200); ir/=np.sqrt((ir**2).sum()); o[:,c]=fftconvolve(x[:,c],ir)[:len(x)]
    return x+wet*o
# wind
w=np.zeros((N,2),np.float32); tt=np.arange(N)/SR; g=.5+.3*np.sin(tt*.21)+.2*np.sin(tt*.083+1)
for c in(0,1): n=r.randn(N); w[:,c]=filt(n,150,480)*.5*g+filt(n,303,320,1)*1.6*np.clip(np.sin(tt*.13+c*.4),0,1)*g
wa=np.full(N,.018); 
def seg(k,v,k2=None):
    a=int((K[k]['start'])*SR); z=K[k2 or k]; b=int((z['start']+z['frames']/24)*SR); wa[a:b]=v
for k in('desert','water','why','eflat','cooder','time','postcard'): seg(k,.05)
seg('ran',.035); seg('club',.004,'T8'); a=int((K['nomusic']['start']+K['nomusic']['caps'][0][1])*SR); b=int(K['L7']['start']*SR); wa[a:b]=0; seg('kinski',.006); 
from scipy.ndimage import uniform_filter1d
wa=uniform_filter1d(wa,SR); mu=rev(G,3.2,1,.42)+rev(PAD,3.8,2,.3); 
mg=np.ones(N); mg[a-SR//2:b]=0; mu*=uniform_filter1d(mg,int(.8*SR))[:,None]; mu+=w*wa[:,None]
v,_=sf.read('voice.wav',dtype='float32'); v=np.interp(np.arange(int(len(v)*2))/2,np.arange(len(v)),v).astype(np.float32); V=np.zeros(N,np.float32); V[:min(N,len(v))]=v[:N]; V=sosfilt(butter(2,75,'high',fs=SR,output='sos'),V)
e=uniform_filter1d(np.abs(V),int(.05*SR)); on=(e>.006).astype(np.float32); on=np.minimum(1,uniform_filter1d(on,int(.9*SR))*1.8); du=1-.62*on
V*=.115/np.sqrt((V[e>.01]**2).mean()); mu*=.9; 
out=mu*du[:,None]; out[:,0]+=V; out[:,1]+=V; vr=rev(np.stack([V,V],1),1.1,5,.05)-np.stack([V,V],1); out+=vr; out=np.tanh(out*1.02)[:int(TT*SR)]; out[-SR*2:]*=np.linspace(1,0,SR*2)[:,None]
sf.write('mix.wav',out,SR); 
q=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
print('voice',q(V[e>.01]),'music under voice',q((mu*du[:,None])[on>.9]),'music in gaps',q((mu*du[:,None])[on<.1]),'peak',np.abs(out).max())
