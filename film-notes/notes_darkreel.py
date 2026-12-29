import subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H,F=1080,1920,24
CREAM=(233,226,211)
def font(s,a):
    f=ImageFont.truetype('/tmp/w/cgI.ttf' if a=='i' else '/tmp/w/cgR.ttf',s)
    f.set_variation_by_name(b'Italic' if a=='i' else b'Regular');return f
def text(lines,y,size,a='i',lh=1.28,track=0):
    L=Image.new('L',(W,H),0);d=ImageDraw.Draw(L);f=font(size,a)
    for i,s in enumerate(lines):
        yy=y+i*size*lh
        if track:
            w=sum(d.textlength(c,font=f)+track for c in s)-track;x=(W-w)/2
            for c in s:d.text((x,yy),c,font=f,fill=255);x+=d.textlength(c,font=f)+track
        else:d.text((W/2,yy),s,font=f,fill=255,anchor='ma')
    b=L.getbbox();assert b[0]>70 and b[2]<W-70,(lines,b)
    return np.asarray(L,np.float32)[...,None]/255
def ease(t,a,b):
    x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
def over(fr,m,o):
    ys=np.flatnonzero(m.any(axis=(1,2)));a,b=ys[0],ys[-1]+1
    k=m[a:b]*o;fr[a:b]=fr[a:b]*(1-k)+np.array(CREAM,np.float32)*k
rng=np.random.default_rng(3);GR=[rng.normal(0,1,(H//2,W//2)).repeat(2,0).repeat(2,1)[...,None].astype(np.float32) for _ in range(6)]
import sys,json;C=json.load(open(sys.argv[1]));SRC=C['src'];SEG=C['segs'];PW,PH=C['pw'],C['ph'];Y0=C['y0'];X0=(W-PW)//2;OUT=C['out']
sel=[]
for a,b in SEG:
    n=round((b-a)*F)
    p=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a+.2),'-i',SRC,'-vf',f'fps={F},hqdn3d=1.5:1.5:3:3,scale={PW}:{PH}:flags=lanczos,unsharp=5:5:0.35','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    sel.append(np.frombuffer(p,np.uint8).reshape(-1,PH,PW,3)[:n])
V=np.concatenate(sel);N=len(V);T=N/F;print(N,T)
line=text(C['line'],C['ly'],66)
cr=text([C['credit']],Y0-60,24,'r',track=4)
p=subprocess.Popen(['ffmpeg','-v','warning','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','/tmp/pe/pv_tmp.mp4'],stdin=subprocess.PIPE)
sw=C['sw'];bg=np.full((H,W,3),(10,10,11),np.float32)
for i in range(N):
    t=i/F;fr=bg.copy()
    fr[Y0:Y0+PH,X0:X0+PW]=V[i]*(1-.96*ease(t,T-1.3,T-.1))*ease(t,0,.6)
    over(fr,line,.95*ease(t,sw,sw+1.4)*(1-ease(t,T-1.0,T-.1)))
    over(fr,cr,.62*ease(t,.2,1.2)*(1-ease(t,T-1.0,T-.1)))
    p.stdin.write(np.clip(fr+GR[i%6]*.7,0,255).astype(np.uint8).tobytes())
p.stdin.close();p.wait()
ins=[]
for q,(a,b) in enumerate(SEG):
    d=(b-a)+(.5 if q<len(SEG)-1 else 0)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(d),'-i',SRC,'-vn','-ac','2','-ar','44100',f'/tmp/pe/a{q}.wav']);ins+=['-i',f'/tmp/pe/a{q}.wav']
n=len(SEG);fc=''.join(f'[{q+1}:a]' for q in range(n))
fc=fc+('acrossfade=d=0.5:c1=tri:c2=tri,' if n==2 else '')+f'loudnorm=I=-18:TP=-2,afade=t=in:d=0.15,afade=t=out:st={T-1.6}:d=1.6[o]'
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/pe/pv_tmp.mp4']+ins+['-filter_complex',fc,'-map','0:v','-map','[o]','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart','-t',str(T),OUT])
