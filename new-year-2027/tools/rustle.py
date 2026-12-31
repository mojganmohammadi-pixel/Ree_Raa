
import numpy as np,subprocess;from scipy.io import wavfile;from scipy.signal import butter,sosfilt
SR,x=wavfile.read('mus_ny.wav');x=x.astype(float)/(32768 if x.dtype==np.int16 else 1);N=len(x);r=np.random.default_rng(5);y=np.zeros((N+SR*2,2))
P=[tuple(map(float,q.split(','))) for q in subprocess.run(['python3','col.py','t'],capture_output=True,text=True).stdout.split()]
def hit(t,pan,g,L=.5):
    n=int(L*SR);u=np.arange(n)/n;e=np.sin(np.pi*u**.55)**2;crackle=np.interp(np.arange(n),np.arange(0,n+400,400),r.random(len(np.arange(0,n+400,400)))**3)
    z=sosfilt(butter(2,[r.uniform(700,1300),r.uniform(3500,6000)],'band',fs=SR,output='sos'),r.normal(0,1,n))*e*(.25+crackle)
    i=max(0,int(t*SR));y[i:i+n,0]+=z*g*(1-max(0,pan)*.7);y[i:i+n,1]+=z*g*(1+min(0,pan)*.7)
for a,b,p in P:hit(a-.2,p,r.uniform(.018,.034));hit(b+.35,p,.012,.45)
x=x*.97+y[:N];print(len(P),np.abs(x).max(),20*np.log10(np.sqrt((y[:N]**2).mean())/np.sqrt((x**2).mean())))
wavfile.write('final.wav',SR,np.clip(x,-.98,.98).astype(np.float32))
