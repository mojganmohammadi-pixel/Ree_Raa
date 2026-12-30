# ink brush line that slowly dissolves in water (dye carried by a slowly changing swirl field)
import numpy as np,cv2,json
W,H=1280,720; m=json.load(open('/tmp/w/meta.json')); n=[x for x in m if x['key']=='ink'][0]['frames']+30
r=np.random.default_rng(11); D=np.zeros((H,W),np.float32); ys,xs=np.mgrid[:H,:W].astype(np.float32)
def noise(s): 
    q=r.normal(size=(H//8,W//8)).astype(np.float32); q=cv2.GaussianBlur(q,(0,0),s/8); return cv2.GaussianBlur(cv2.resize(q/q.std(),(W,H),interpolation=cv2.INTER_CUBIC),(0,0),7)
P=[(noise(s),noise(s),a) for s,a in((130,60),(62,26),(30,9))]
S=140; p=np.linspace(0,1,1400); X=130+1020*p; Y=400-120*np.sin(p*np.pi*1.15+.2)+70*p*p; w=(20+13*np.sin(p*9+1)+7*np.sin(p*23))*np.clip(p*14,0,1)**.5*np.clip((1-p)*2.2,0,1)**.8+1.5
out=open('/tmp/w/raw/ink.gray','wb'); tex=cv2.blur(r.normal(size=(H,W)).astype(np.float32),(31,1)); tex/=tex.std()
for i in range(n):
    a,b=(int(1400*min(1,max(0,j/62))**.8) for j in(i,i+1))
    if b>a:
        q=np.zeros((H,W),np.float32)
        for k in range(a,min(b,1400)): cv2.circle(q,(int(X[k]*8),int(Y[k]*8)),int(max(1,w[k])*8),1,-1,cv2.LINE_AA,3)
        q=cv2.GaussianBlur(q,(0,0),1.2)*np.clip(.93+.10*tex,0,1).astype(np.float32); D=np.maximum(D,q)
    th=i/24*.22; psi=sum(A*(np.cos(th+k)*u+np.sin(th+k)*v) for k,(u,v,A) in enumerate(P)); g=min(1,max(0,(i-34)/110))**1.3*1.25
    vx=np.gradient(psi,axis=0)*g; vy=-np.gradient(psi,axis=1)*g
    D=cv2.remap(D,(xs-vx).astype(np.float32),(ys-vy-.05*g).astype(np.float32),cv2.INTER_CUBIC); D=np.clip(D,0,1.2)*(1-.0012*g)
    if i%3==0: D=cv2.GaussianBlur(D,(0,0),.42+.25*g)
    out.write((np.clip(D,0,1)*255).astype(np.uint8).tobytes())
print(n)
