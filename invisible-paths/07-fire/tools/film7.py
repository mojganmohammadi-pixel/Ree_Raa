import sys,json,subprocess
from vis7 import *
from script7 import CH
def load(cid):
    ci=[c[0] for c in CH].index(cid); _,title,scn=CH[ci]; me=json.load(open(cid+'.json')); out=[]
    for i,((k,(kind,p),_),m) in enumerate(zip(scn,me)): out.append(dict(kind=kind,p=p,i=i+ci,D=m['frames']/24,n=m['frames'],t0=m['start'],cap=m['caps'],tone=TONE.get(kind,'cool')))
    return ci,title,out
_x=np.linspace(0,1,256); _s=_x**(1/1.75)
def lut(r,g,b,k=(0,.25,.6,1)): return np.stack([np.interp(_s,k,v) for v in(r,g,b)],1)
L3=dict(cool=lut((8,48,140,236),(10,57,152,239),(13,67,163,238)),paper=lut((14,62,160,238),(12,54,150,232),(11,46,134,219)),wood=lut((10,62,158,240),(9,51,137,228),(9,42,112,205)),hot=lut((9,92,226,255),(8,36,120,226),(9,20,48,150)))
L3['ochre']=lut((12,58,176,246),(18,72,146,232),(28,92,112,206))
L3['night']=lut((8,46,186,255),(10,55,158,226),(13,66,122,168))
L3['coal']=lut((7,44,206,255),(8,36,104,232),(11,33,42,176),(0,.25,.66,1))
VIG=(1-.42*np.clip(np.sqrt(((XX-W/2)/(W/2))**2+((YY-H/2)/(H/2))**2)-.35,0,1)**1.6).astype(np.float32)
# tone curves are applied to an 8-bit picture stored with a square-root scale and noise, so dark areas do not band
_q=(np.arange(256)/255.)**2; L8={k:np.stack([np.interp(_q,_x,v[:,c]) for c in range(3)],1).clip(0,255) for k,v in L3.items()}
_g=np.random.default_rng(3); GR=[cv2.GaussianBlur(_g.normal(0,1,(H,W)).astype(np.float32),(0,0),.8)*.0075 for _ in range(5)]
def colour(g,tone,n,mix=0):
    if tone!='paper': g=g*VIG
    q=((np.sqrt(np.clip(g,0,1))+GR[n*3%5])*255+.5).clip(0,255).astype(np.uint8)
    l=L8['hot']*mix+L8['cool']*(1-mix) if tone=='fire' else L8[tone]; return cv2.LUT(cv2.merge([q,q,q]),l[None].round().astype(np.uint8))
CG,CGI='/tmp/w/fonts/CG-Regular.ttf','/tmp/w/fonts/CG-Italic.ttf'
IN=lambda s,w='Light':ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
def spaced(d,y,s,f,tr):
    w=sum(d.textlength(c,font=f)+tr for c in s)-tr; x=(W-w)/2
    for c in s: d.text((x,y),c,font=f,fill=255,anchor='ls'); x+=d.textlength(c,font=f)+tr
def band(key,draw,pad=26):          # text mask cut to its own band of rows
    def f():
        m=Image.new('L',(W,H)); draw(ImageDraw.Draw(m)); a=np.asarray(m); r=np.where(a.max(1)>0)[0]; y0,y1=max(0,r[0]-pad),min(H,r[-1]+pad); a=a[y0:y1].astype(np.float32)/255; return y0,y1,a[...,None],np.clip(cv2.GaussianBlur(a,(0,0),9)*1.5,0,.6)[...,None]
    return memo(key,f)
def wrap(d,s,f):
    if d.textlength(s,font=f)<1350: return [s]
    w=s.split(); L=lambda a,b:d.textlength(' '.join(w[a:b]),font=f); n=3 if L(0,None)>2600 else 2
    if n==2: i=min(range(1,len(w)),key=lambda i:abs(L(0,i)-L(i,None))-(90 if w[i-1][-1] in '.,?' else 0)); return [' '.join(w[:i]),' '.join(w[i:])]
    out=[];a=0
    for z in range(3):
        if z==2: out.append(' '.join(w[a:])); break
        tgt=L(a,None)/(3-z); i=min(range(a+1,len(w)),key=lambda i:abs(L(a,i)-tgt)-(60 if w[i-1][-1] in '.,?' else 0)); out.append(' '.join(w[a:i])); a=i
    return out
def capm(s):
    def dr(d):
        f=IN(35,'Regular'); q=wrap(d,s,f)
        for i,l in enumerate(q): d.text((W/2,H-78-(len(q)-1-i)*50),l,font=f,fill=255,anchor='ms')
    return band('c'+s,dr)
GRAD=(np.linspace(0,1,330)**1.1)[:,None,None].astype(np.float32); CREAM=np.array((238,236,228),np.float32); DARK=np.array((30,28,27),np.float32)
NUM=['I','II','III','IV','V','VI','VII','VIII','IX','X']; XF=.8
def put(im,m,al,col,shade=True):
    y0,y1,a,sh=m; r=im[y0:y1].astype(np.float32)
    if shade: r*=1-sh*al
    a=a*al*.96; im[y0:y1]=(r*(1-a)+col*a).clip(0,255).astype(np.uint8)
def pic(S,u,n): return colour(SC[S['kind']](u,S),S['tone'],n,0)
def frame(ch,j):
    ci,title,ss=ch; t=j/24; T=ss[-1]['t0']+ss[-1]['D']; i=max(k for k,s in enumerate(ss) if s['t0']<=t+1e-6); S=ss[i]; u=t-S['t0']; im=pic(S,u,j); e=S['D']-u
    if e<XF and i+1<len(ss): im=cv2.addWeighted(im,e/XF,pic(ss[i+1],0,j),1-e/XF,0)
    im=im.copy()
    if i==0 and ci>0 and u<5.0:
        a=ease((u-.7)/1.2)*ease((4.9-u)/.9)
        if a>0:
            im=cv2.convertScaleAbs(im,alpha=1-.45*a) if S['tone']!='paper' else im
            put(im,band('T'+title,lambda d:(d.text((W/2,560),title,font=ImageFont.truetype(CGI,78),fill=255,anchor='ms'),spaced(d,455,NUM[ci],ImageFont.truetype(CG,40),8))),a,DARK if S['tone']=='paper' else CREAM,S['tone']!='paper')
    for a,b,s in S['cap']:
        b=min(b+.35,S['D'])
        if a-.15<u<b and not s.endswith('The Invisible Paths.'):
            al=min(1,(u-a+.15)/.25,(b-u)/.25)
            if S['tone']=='paper' : put(im,capm(s),al,DARK,False)
            else: r=im[H-330:].astype(np.float32); im[H-330:]=(r*(1-(.72 if S['tone']=='wood' else .55)*al*GRAD)).astype(np.uint8); put(im,capm(s),al,CREAM)
    if S['p'].get('title') or S['p'].get('end'):
        a=ease((u-S['cap'][-1][0]-.5)/1.6)*(ease((S['D']-u-.4)/1.2) if S['p'].get('title') else 1)
        if a>0:
            en=S['p'].get('end'); im=cv2.convertScaleAbs(im,alpha=1-.5*a)
            put(im,band('END',lambda d:(d.text((W/2,520),'The Invisible Paths',font=ImageFont.truetype(CGI,124),fill=255,anchor='ms'),spaced(d,618,'NEXT   ·   WIND, THE WAYS OF OTHERS' if en else 'SEVEN   ·   FIRE',IN(24),9),spaced(d,905,'REERAA',IN(22),9) if en else None)),a,CREAM)
    f=min(1,t/1.0,(T-t)/(1.4 if ci<8 else 3)); return im if f>=1 else cv2.convertScaleAbs(im,alpha=max(0,f))
if __name__=='__main__':
    m=sys.argv[1]
    if m=='prep':
        os.makedirs('clips',exist_ok=True); J=[]
        for c in CH:
            for S in load(c[0])[2]:
                k=S['p'].get('k')
                if S['kind']=='ink': J.append(('ink',k,S['D']))
                if S['kind'] in('clip','aperture'): J.append(('clip',k,max(S['D'],19 if k in('pondA','pondC','lakeB') else 0)))
        print('\n'.join(f'{a} {b} {c:.1f}' for a,b,c in J))
    if m=='ink': ink_sim(sys.argv[2],float(sys.argv[3]))
    if m=='clip': extract(sys.argv[2],float(sys.argv[3]))
    if m=='at':      # chapter fraction-of-scene stills: every scene at given fractions
        ch=load(sys.argv[2]); fr=[float(x) for x in sys.argv[3:]]; import time; q=[]
        for S in ch[2]:
            for f in fr:
                j=int((S['t0']+f*S['D'])*24); z=time.time(); im=frame(ch,j); print(sys.argv[2],S['kind'],round(time.time()-z,2),flush=True); q.append(cv2.resize(im[...,::-1],(480,270),interpolation=cv2.INTER_AREA))
        while len(q)%4: q.append(q[0]*0)
        cv2.imwrite(f'st_{sys.argv[2]}.jpg',np.vstack([np.hstack(q[i:i+4]) for i in range(0,len(q),4)]))
    if m=='big':
        ch=load(sys.argv[2]); S=[x for x,k in zip(ch[2],json.load(open(sys.argv[2]+'.json'))) if k['key']==sys.argv[3]][0]; cv2.imwrite(sys.argv[5],cv2.resize(frame(ch,int((S['t0']+float(sys.argv[4])*S['D'])*24))[...,::-1],(1280,720),interpolation=cv2.INTER_AREA))
    if m=='part':
        cid,a,b,o=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; ch=load(cid)
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-threads','1','-c:v','libx264','-preset','superfast','-crf','18','-pix_fmt','yuv420p',o+'.tmp.mp4'],stdin=subprocess.PIPE)
        for j in range(a,b): p.stdin.write(frame(ch,j).tobytes())
        p.stdin.close(); p.wait(); os.rename(o+'.tmp.mp4',o)
