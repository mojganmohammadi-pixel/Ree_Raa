"""Quiet rain, wind and water under the music; timed to the pictures."""
import sys,numpy as np,subprocess; sys.path.insert(0,'/tmp/w')
import moods2 as m
SR=44100; D=m.TOTAL; n=int(D*SR); r=np.random.default_rng(11); T=np.arange(n)/SR
def band(x,lo,hi,tilt=0):           # smooth FFT filter
    F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); f[0]=1
    return np.fft.irfft(F/(1+(lo/f)**4)/(1+(f/hi)**4)*(f/1000)**tilt,len(x))
def nz(lo,hi,tilt=-.5): x=band(r.normal(0,1,n),lo,hi,tilt); return x/x.std()
def slow(period,lo,hi):             # slow random swell between lo and hi
    k=int(D/period)+3; return np.interp(T,np.arange(k)*period,r.uniform(lo,hi,k))
def env(pts): return np.interp(T,*zip(*pts))
db=lambda x:10**(x/20)
def rain():
    out=[]
    base=nz(500,7000)
    for c in range(2):
        d=np.zeros(n); k=int(D*70); p=r.integers(0,n-900,k); a=r.exponential(1,k)**1.5
        for i in range(0,k):
            f=r.uniform(1200,5200); L=int(r.uniform(120,500)); t=np.arange(L)/SR
            d[p[i]:p[i]+L]+=a[i]*np.sin(2*np.pi*f*t)*np.exp(-t*SR/L*5)
        d=band(d,700,6500); d/=d.std(); d=3*np.tanh(d/3); out.append(.55*base+.45*nz(500,7000)+.6*d)
    return np.stack(out)
def wind():
    g=slow(3.1,.25,1); return np.stack([(nz(90,420,-1)*g+.35*nz(400,900,-1)*g**2)*slow(4.3,.7,1) for _ in range(2)])
def water():
    o=[]
    for c in range(2):
        x=nz(250,1500)*slow(.42,0,1)**2; o.append(x*slow(2.7,.5,1))
    return np.stack(o)
S,E,O=m.ST,m.END_OF,m.opening
o=[O(i) for i in range(m.N)]
L=lambda pts:db(1)*env([(t,db(v)) for t,v in pts])
wl=L([(0,-60),(2,-38),(S[1],-37),(o[1][0]+1.5,-31),(o[1][2],-31),(S[2]+1,-37),(S[6],-37),(S[7],-46),(S[9]+2,-44),(S[13],-46),(S[15],-38),(o[16][0]+1.5,-32),(o[16][2],-32),(S[17]+1,-37),(148,-38),(156,-36),(164,-38),(171,-36),(176,-40),(D,-70)])
rl=L([(0,-80),(S[6]-1,-80),(S[6]+2,-37),(o[7][0],-36),(o[7][0]+2,-29.5),(o[7][2],-29.5),(S[8]+1.5,-36),(S[9]+2,-36),(S[10]+2,-80),(S[18]-1,-80),(S[18]+2,-38),(m.OPEN,-37),(m.OPEN+3,-31),(m.CLOSE,-31),(S[19]+2,-44),(172,-80),(D,-80)])
al=L([(0,-80),(S[9]+4,-80),(S[10]+1,-39),(o[11][0]+1.5,-33),(o[11][2],-33),(S[12]+1,-38),(S[13]+2,-80),(163,-80),(166,-40),(171,-40),(175,-80),(D,-80)])
R,Wd,Wt=rain(),wind(),water(); R/=R.std(); Wd/=Wd.std(); Wt/=Wt.std()
for q,nm in ((R,"R"),(Wd,"W"),(Wt,"A")): print(nm,"crest",abs(q).max(),"at",np.abs(q).max(0).argmax()/SR)
x=R*rl+Wd*wl*db(2)+Wt*al*db(3)
x=x.astype(np.float32); print('peak',abs(x).max())
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','/tmp/w/amb.wav'],input=x.T.tobytes(),check=True)
for a,b,nm in ((26,30,'plain'),(o[7][0]+2,o[7][2],'rain open'),(o[11][0]+2,o[11][2],'water open'),(156,162,'night')):
    q=x[:,int(a*SR):int(b*SR)]; print(nm,round(20*np.log10(q.std()),1))
