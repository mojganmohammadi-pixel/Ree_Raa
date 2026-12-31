# sample: the drawn man inside Reeraa's own photographs. python3 photo.py still | render KEY
import sys,subprocess,film
from film import *
from sc1 import C,E,bird
def load(k,x0,y0,w):
    a=cv2.cvtColor(cv2.imread(f'/tmp/pt/ph/{k}.png'),cv2.COLOR_BGR2RGB); h=int(w*9/16)
    if k=='4d45eb97': q=np.zeros(a.shape[:2],np.uint8); cv2.rectangle(q,(330,484),(366,512),255,-1); a=cv2.inpaint(a,q,5,cv2.INPAINT_TELEA)
    a=a[y0:y0+h,x0:x0+w]
    a=cv2.bilateralFilter(a,7,28,5); a=cv2.resize(a,(2112,1188),interpolation=cv2.INTER_CUBIC); a=cv2.bilateralFilter(a,9,22,7); b=cv2.GaussianBlur(a,(0,0),2.2); return cv2.addWeighted(a,1.5,b,-.5,0)
P=dict(sun=load('4d45eb97',2,215,800),des=load('21a7efdf',8,148,804),way=load('372efcfc',6,140,812),road=load('7bcc9ebd',4,150,810),rail=load('d168cd19',30,235,770),wire=load('3cbdd6d2',4,130,800))
def ph(k,z=1.,px=.5,py=.5):
    "z 1..1.1 zoom; px,py 0..1 position"
    s=z*W/2112*1.0+0; s=max(s,W/2112); w,h=2112*s,1188*s; return cv2.warpAffine(P[k],np.float32([[s,0,-(w-W)*px],[0,s,-(h-H)*py]]),(W,H),flags=cv2.INTER_LINEAR)
def shadow(im,x,y,s,a=.45): lay(im,a,lambda z:ell(z,x+s*.5,y+4,s,s*.09,(14,10,18)))
def man(im,x,y,h,ph_,walk=1.,face=1,**k): shadow(im,x,y,h*.34); person(im,x,y,h,ph_,walk,face,hat='cap',tie=(214,186,84),**k)
def title(m,t,d):
    im=mul(ph('sun',1.10-.06*t/d,.5,.6),.8); a=1-up(t,d-1.2,1); T(im,'HOW TO SEE',W/2,130,CR,min(up(t,.4,1),a),'Regular',30,tr=16)
    b=min(up(t,1.0,1.2),a); T(im,'Paris',800,690,CR,b,'cg',250,'rm'); T(im,'Texas',930,690,CR,min(up(t,2.4,1.2),a),'cg',250,'lm'); k=up(t,1.8,.6)*a; lay(im,k,lambda z:comma(z,846,760,46*(1+.06*math.sin(t*3)),RED))
    T(im,'A FILM COURSE IN TEN LESSONS',W/2,890,CR,min(up(t,3.4,1),a),'Regular',24,tr=10); return im,()
def desert_(m,t,d):
    c=C(m); im=ph('des',1.0+.1*t/d,.35,.9); g=up(t,c[1]-.6,1.6)
    if g<1: z=im.copy(); man(z,1250-t*16,905,120,t*5.2,1,-1,shade=.7); 
    if g>0: q=ph('des',1.08,.35,.9); man(q,960,985,640,t*4.4 if t<c[1]+1 else (c[1]+1)*4.4,1-.9*up(t,c[1]+.6,.6),1,shade=.95); 
    im=z if g<=0 else q if g>=1 else cv2.addWeighted(z,1-g,q,g,0)
    dark=(26,18,34)
    for i,(s,p,u,an,cc) in enumerate([('a dusty suit',(930,640),(640,700),'rm',dark),('a tie',(1000,530),(1290,560),'lm',dark),('a red cap',(1000,365),(1290,300),'lm',(150,16,16))]): note(im,p,u,s,up(t,c[1]+1.6+i*1.15,.6),(250,244,230),an,40)
    return im,()
def water(m,t,d):
    c=C(m); im=ph('way',1.10,.1+.6*t/d,.8); X=1240-t*20; td=c[0]+3.4; man(im,X,985,400,t*4.6,.95,1,shade=.85,arms=((.5-.5*up(t,3.2,.4),2.1-1.8*up(t,3.2,.4)),(-.2,.3)) if t<4.4 else None)
    if t<td: bx,by=X+72,675
    else: q=t-td; bx,by=1240-td*20+72-q*40,min(975,695+900*q*q)
    ell(im,bx,by,17,28,(226,238,234),rot=0 if t<td else min(90,(t-td)*300)); poly(im,[(-20,H),(-20,560),(120,470),(330,480),(420,560),(520,760),(640,H)],(44,26,32)); bird(im,250,470,170,(26,16,22),t); return im,()
def time_(m,t,d):
    u=t/d; im=ph('road',1.0+.1*u,.72,.75); im=cv2.convertScaleAbs(im); k=ez(u); n=cv2.multiply(im,np.full_like(im,(120,104,170)),scale=1/255.); im=cv2.addWeighted(im,1-k,n,k,0)
    x,y=1405,940; glow(im,1203-20*u,310-50*u,34,(150,120,70),up(t,d*.55,2)); person(im,x,y,250,0,0,-1,hat='cap',shade=.8-.35*k,tie=(214,186,84)); return im,()
TR=lambda im,c,s=.5:cv2.addWeighted(cv2.multiply(cv2.merge([cv2.cvtColor(im,cv2.COLOR_RGB2GRAY)]*3),np.full_like(im,c),scale=1/170.),1,im,0,0)
def blue(m,t,d):
    c=C(m); im=ph('rail',1.0+.1*t/d,.5,.6); im=cv2.multiply(im,np.full_like(im,(120,160,235)),scale=1/255.); k=up(t,c[1]-.5,.6)
    if k>0:
        z=mul(im,.5)
        for i,(p,cc,s,oy) in enumerate([('sun',(226,40,34),'what I want',270),('road',(44,160,110),'where I am',330),('des',(50,104,196),'how far it is',420)]):
            b=ez((t-c[1+i]+.1)/.6); y0=i*360; v=TR(ph(p,1.02+.08*t/d,.5,.5),cc); w=int(W*b)
            if w>0: z[y0:y0+360,:w]=v[oy:oy+360,:w]
            T(z,s,W/2,y0+(180 if i<2 else 130),CR,up(t,c[1+i]+.5,.5),'cgi',150)
        im=cv2.addWeighted(im,1-k,z,k,0)
    return im,()
FN.update(title=title,desert=desert_,water=water,time=time_,blue=blue); K=['title','desert','water','time','blue']
if __name__=='__main__':
    if sys.argv[1]=='still':
        o=[]
        for a in sys.argv[2:]:
            k,q=a.split(':'); m=[x for x in M if x['key']==k][0]; o.append(cv2.resize(frame(m,int(float(q)*(m['frames']-1))),(640,360),interpolation=cv2.INTER_AREA))
        o+=[np.zeros_like(o[0])]*(-len(o)%3); Image.fromarray(np.vstack([np.hstack(o[i:i+3]) for i in range(0,len(o),3)])).save('/tmp/pt/ps.png')
    else:
        k=sys.argv[2]; m=[x for x in M if x['key']==k][0]
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-c:v','libx264','-preset','slow','-crf','20','-threads','1','-pix_fmt','yuv420p',f'ph_{k}.mp4'],stdin=subprocess.PIPE)
        for f in range(m['frames']): p.stdin.write(frame(m,f).tobytes())
        p.stdin.close(); assert p.wait()==0
