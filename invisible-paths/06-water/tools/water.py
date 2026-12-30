# water surface: exact linear capillary-gravity waves in Fourier space, seen by a low camera, reflecting a dark street
import numpy as np,cv2
cv2.setNumThreads(1)
W,H=1920,1080; M=512; L=3.2
kx=2*np.pi*np.fft.fftfreq(M,L/M).astype(np.float32); KX,KY=np.meshgrid(kx[:M//2+1].copy(),kx); KX=np.abs(KX)
K=np.sqrt(KX**2+KY**2); OM=np.sqrt(9.81*K+7.3e-5*K**3); DAMP=np.exp
def drops(ds,t):
    F=np.zeros(K.shape,np.complex64)
    for x,y,t0,a,r in ds:                       # x,y metres, impact time, strength, radius
        s=t-t0
        if 0<s<14: F+=3.2*a*r*r*2*np.pi*(M/L)**2*np.exp(-.5*(K*r)**2-(.10+.00045*K*K)*s-1j*(KX*(x+L/2)+KY*y))*(np.sin(OM*s)*1.0)
    return F
_r=np.random.default_rng(4); Z=(_r.normal(size=K.shape)+1j*_r.normal(size=K.shape)).astype(np.complex64)
def swell(t,amp,lam,ang=.6,spread=2,sharp=1.0):
    k0=2*np.pi/lam; d=np.maximum(0,(KX*np.cos(ang)+KY*np.sin(ang))/np.maximum(K,1e-6))**spread
    S=np.exp(-.5*((np.log(np.maximum(K,1e-6)/k0))/(.55*sharp))**2)*d; S[0,0]=0
    S=S/np.sqrt((S**2).sum()*2)*M*M
    return amp*S*Z*np.exp(-1j*OM*t)
def slopes(F):
    return np.fft.irfft2(1j*KX*F,s=(M,M)).astype(np.float32),np.fft.irfft2(1j*KY*F,s=(M,M)).astype(np.float32)
def env_street(seed=5):
    # az -90..90 deg over 1536 px, elevation 0..90 over 768 (row 0 = horizon)
    w,h=1536,768; el=np.linspace(0,90,h)[:,None]; az=np.linspace(-90,90,w)[None]
    e=.030+.085*np.exp(-el/16)+.0*az
    e=e*(1+.5*np.exp(-((az+18)/40)**2))
    e+=.95*np.exp(-((az-5)/5.0)**4)*(1/(1+np.exp((np.abs(el-27)-10)/1.2)))          # a pale window
    e*=1-.75*(np.exp(-((az-5)/.35)**2)+np.exp(-((el-28)/.4)**2)*(np.abs(az-5)<6))*(np.abs(el-27)<12)
    e+=.35*np.exp(-((az+31)**2+(el-17)**2)/9)                                       # a far lamp
    m=np.ones((h,w),np.float32); r=np.random.default_rng(seed)
    def br(x,y,a,l,wd,n):
        if n==0 or l<4: return
        x2,y2=x+l*np.cos(a),y+l*np.sin(a); cv2.line(m,(int(x*8),int(y*8)),(int(x2*8),int(y2*8)),.12,max(1,int(wd)),cv2.LINE_AA,3)
        for _ in range(2+(r.random()<.45)): br(x2,y2,a+r.normal(0,.42),l*r.uniform(.68,.86),wd*.66,n-1)
    br(560,0,np.pi/2,120,17,8); br(1130,0,np.pi/2-.1,80,12,7)
    e=cv2.GaussianBlur((e*m).astype(np.float32),(0,0),2.2)
    return e
ENV=env_street()
class Cam:
    def __init__(s,h=.42,pitch=24,fov=42,z0=0,zoom=1):
        s.h=h; p=np.radians(pitch); f=(W/2)/np.tan(np.radians(fov)/2); x,y=np.meshgrid((np.arange(W)-W/2+.5)/f,(H/2-np.arange(H)-.5)/f)
        d=np.stack([x,np.cos(p)+y*np.sin(p),-np.sin(p)+y*np.cos(p)],0).astype(np.float32); d/=np.sqrt((d**2).sum(0)); s.d=d; s.f=f; s.p=p
        T=np.where(d[2]<-.02,h/np.maximum(-d[2],.02),h/.02); s.T=T; s.X=(d[0]*T).astype(np.float32); s.Y=(d[1]*T).astype(np.float32)
    def proj(s,x,y,z):
        z=z-s.h; u=y*np.cos(s.p)-z*np.sin(s.p); v=y*np.sin(s.p)+z*np.cos(s.p); return W/2+s.f*x/u,H/2-s.f*v/u,s.f/u
ox=L/2
def surface(cam,F,env=ENV,gain=1.0,focus=None,deep=.012):
    sx,sy=slopes(F); q=M/L
    mx=np.mod((cam.X+ox)*q,M).astype(np.float32); my=np.mod(cam.Y*q,M).astype(np.float32)
    pad=lambda a:np.pad(a,((0,2),(0,2)),'wrap')
    fl=np.clip(1.6/cam.T,0,1).astype(np.float32)               # far ripples average out
    a=cv2.remap(pad(sx),mx,my,cv2.INTER_LINEAR)*fl; b=cv2.remap(pad(sy),mx,my,cv2.INTER_LINEAR)*fl
    n=1/np.sqrt(1+a*a+b*b); nx,ny,nz=-a*n,-b*n,n; d=cam.d
    c=d[0]*nx+d[1]*ny+d[2]*nz; r0=d[0]-2*c*nx; r1=d[1]-2*c*ny; r2=np.clip(d[2]-2*c*nz,0,1)
    fr=.02+.98*(1-np.clip(-c,0,1))**5; fr=fr**.55                # lifted so that the far light stays visible close by
    az=np.degrees(np.arctan2(r0,np.maximum(r1,1e-3))); el=np.degrees(np.arcsin(r2))
    v=cv2.remap(env,((az+90)*1536/180).astype(np.float32),(el*768/90).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    g=deep+v*fr*gain*2.1
    if focus:
        y0=cam.proj(0,focus,0)[1]; w=np.abs(np.arange(H)-y0)/H; m=np.clip((w-.10)*2.6,0,1)[:,None].astype(np.float32)
        q=cv2.resize(cv2.GaussianBlur(cv2.resize(g,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),3.2),(W,H)); g=g*(1-m)+q*m
    return g
def bead(g,cam,x,y,z,r,blur=0):
    u,v,s=cam.proj(x,y,z); R=max(2.2,r*s); by=int(blur*s); x0,x1=int(u-R*2),int(u+R*2)+1; y0,y1=int(v-R*2-by),int(v+R*2)+1
    x0,x1=max(0,x0),min(W,x1); y0,y1=max(0,y0),min(H,y1)
    if x1<=x0 or y1<=y0: return
    yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32); dy=np.where(yy<v,np.minimum(0,yy-v+by),yy-v); q=np.sqrt((xx-u)**2+dy**2)/R
    m=np.clip((1-q)*R/1.5+.5,0,1); col=.05+.75*np.clip(q,0,1)**6+1.5*np.exp(-(((xx-u+R*.35)/(R*.22))**2+((dy+R*.35)/(R*.3))**2))
    if by: col=.32*np.exp(-((xx-u)/(R*.5))**2)+.05; m=m*.6
    g[y0:y1,x0:x1]=g[y0:y1,x0:x1]*(1-m)+col*m
def falling(g,cam,ds,t):
    for x,y,t0,a,r in ds:
        s=t-t0; R=.0055*min(1.3,a/.05)
        if -.32<s<=0: z=-s*2.2+4.9*s*s; bead(g,cam,x,y,z+R,R,.045)
        if a>=.03 and .10<s<.42:
            q=(s-.10)/.32; z=.052*4*q*(1-q); bead(g,cam,x,y,z,R*.8)
            if q<.7: 
                u,v,sc=cam.proj(x,y,0); u2,v2,_=cam.proj(x,y,z); cv2.line(g,(int(u),int(v)),(int(u2),int(v2)),.16,max(2,int(.0035*sc*(1-q))),cv2.LINE_AA)
def rebound(ds): return ds+[(x,y,t0+.43,a*.42,r*.8) for x,y,t0,a,r in ds if a>=.03]
