import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
OUT=sys.argv[1]; ONLY=sys.argv[2:]
U=[l.strip() for l in open('/tmp/dist/list.txt')]
R='/mnt/project-files/IMG_%s.jpeg'
SONG='/mnt/project-files/instagram-antonioni/songs/Beneath the Skin v1.mp3'
W,H,FPS,DUR=1080,1920,24,14
SER='/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf'
THIN='/usr/share/fonts/opentype/inter/Inter-ExtraLight.otf'
LIGHT='/usr/share/fonts/opentype/inter/Inter-Light.otf'
BG=(11,10,10)
# title, top, bottom, mode, line A, line B, gap start, gap end
EP=[
 ('Faces Without Names', R%'0118', U[100], 'bw', '— Do I know you?', '— You did, once.', 24, 190),
 ('The Unspoken', U[66], U[59], 'warm', '— Say something.', '— …', 24, 190),
 ('A Sunday Afternoon', U[61], U[96], 'warm', '— What time is it?', '— Still Sunday.', 24, 190),
 ('Strangers at Dinner', U[112], U[165], 'bw', '— We used to talk, you know.', '— Pass the salt.', 24, 190),
 ('Almost Together', U[32], U[33], 'warm', '— Come closer.', '— I am close.', 200, 14),
 ('The Last Conversation', U[167], U[97], 'bw', '— We should talk.', '— We are talking.', 24, 190),
 ("Nobody's Home", U[0], R%'0175', 'warm', '— Hello?', '(no one answers)', 24, 190),
 ('Before Goodbye', U[110], U[68], 'bw', "— Don't say it yet.", "— I won't.", 24, 190),
 ('Two', R%'0120', R%'0121', 'warm', '— Just us?', '— Just us.', 190, 4),
]
N=len(EP)
def grade(im,mode):
    if mode=='bw':
        g=ImageOps.autocontrast(ImageOps.grayscale(im),cutoff=0.6)
        g=g.point(lambda v:int(14+v*0.90))
        return Image.merge('RGB',[g.point(lambda v:min(255,v+3)),g,g.point(lambda v:int(v*0.95))])
    # Cassavetes 16mm warm: lower saturation, warm mids, lifted blacks
    im=ImageEnhance.Color(im).enhance(0.62); im=ImageEnhance.Contrast(im).enhance(1.08)
    a=np.asarray(im).astype(float)/255
    a=a*np.array([1.06,0.98,0.84]); a=a*0.90+0.05
    return Image.fromarray(np.clip(a*255,0,255).astype(np.uint8))
PW,PH=1000,640
def prep(path,mode):
    im=ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    s=max(PW*1.12/im.width, PH*1.12/im.height)
    im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    return grade(im,mode).filter(ImageFilter.UnsharpMask(2,50,2))
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
rng=np.random.default_rng(7)
grain=[rng.normal(0,6.0,(H//2,W//2)).astype(np.float32) for _ in range(8)]
yy,xx=np.mgrid[0:H,0:W]; vig=np.clip(1-0.32*(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/1.7))**2),0.55,1)[...,None].astype(np.float32)
# handheld: smooth random walk per photo
def shake(seed,n):
    r=np.random.default_rng(seed); x=np.cumsum(r.normal(0,1,(n,2)),0)
    k=np.ones(9)/9; x=np.stack([np.convolve(x[:,i],k,'same') for i in range(2)],1)
    x-=x.mean(0); return x/ (np.abs(x).max()+1e-6)*7
def tw(d,t,f): return d.textlength(t,font=f)
fH=ImageFont.truetype(THIN,24); fN=ImageFont.truetype(THIN,24)
fT=ImageFont.truetype(SER,64); fD=ImageFont.truetype(LIGHT,34); fDi=ImageFont.truetype(SER,34); fS=ImageFont.truetype(THIN,22)
for i,(title,ta,tb,mode,la,lb,g0,g1) in enumerate(EP):
    k=i+1
    if ONLY and str(k) not in ONLY: continue
    A=prep(ta,mode); B=prep(tb,mode); nF=DUR*FPS
    sa=shake(k*11,nF); sb=shake(k*13+5,nF)
    off=20+14*i
    out=f'{OUT}/Distance_{k:02d}_{title.replace(" ","-").replace(chr(39),"")}.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
      '-ss',str(off),'-t',str(DUR),'-i',SONG,'-filter:a',f'afade=t=in:d=0.8,afade=t=out:st={DUR-1.5}:d=1.5',
      '-c:v','libx264','-crf','26','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for f in range(nF):
        t=f/FPS
        gap=g0+(g1-g0)*ease((t-0.8)/(DUR-3.0))
        mid=930
        ya=int(mid-gap/2-PH); yb=int(mid+gap/2)
        fr=Image.new('RGB',(W,H),BG)
        for img,y,s,dirn in ((A,ya,sa[f],1),(B,yb,sb[f],-1)):
            z=1.10-0.05*(t/DUR)
            cx=img.width/2+dirn*18*(t/DUR)+s[0]; cy=img.height/2+s[1]
            box=(cx-PW*z/1.12*img.width/(img.width)/1, 0,0,0)
            bw_,bh_=PW*z/1.12*(img.width/ (PW*1.12)) if False else PW*z, PH*z
            # crop in source scale
            sc=img.width/(img.width)  # 1
            box=(cx-PW*z/2/1.0*1, cy-PH*z/2, cx+PW*z/2, cy+PH*z/2)
            ph=img.resize((PW,PH),Image.BILINEAR,box=box)
            fr.paste(ph,((W-PW)//2,y))
        d=ImageDraw.Draw(fr,'RGBA')
        hd='T H E   D I S T A N C E   B E T W E E N   U S'
        a=ease(t/0.8); d.text(((W-tw(d,hd,fH))/2,118),hd,font=fH,fill=(226,222,214,int(200*a)))
        nm=f'{k:02d} / {N:02d}'; d.text(((W-tw(d,nm,fN))/2,156),nm,font=fN,fill=(200,196,188,int(170*a)))
        # dialogue in the gap (or below when gap small)
        for txt,t0,t1,fnt in ((la,2.0,6.6,fD),(lb,7.0,11.6,fDi if lb.startswith('(') else fD)):
            a=min(ease((t-t0)/0.5),ease((t1-t)/0.5))
            if a<=0: continue
            yt=mid-21 if gap>60 else yb+PH+40
            col=(240,232,190) if not lb.startswith('(') or txt!=lb else (200,196,186)
            d.text(((W-tw(d,txt,fnt))/2,yt),txt,font=fnt,fill=col+(int(255*a),))
        a=ease((t-0.6)/1.2)
        ty=1700
        d.text(((W-tw(d,title,fT))/2,ty),title,font=fT,fill=(238,234,224,int(255*a)))
        sig='Reeraa' if k<N else 'a series by Reeraa'
        a=ease((t-9)/1.5); d.text((W-60-tw(d,sig,fS),1840),sig,font=fS,fill=(150,146,140,int(190*a)))
        X=np.asarray(fr).astype(np.float32)
        g=np.kron(grain[f%8],np.ones((2,2),np.float32))[...,None]
        flick=1+0.018*np.sin(f*1.7)*np.cos(f*0.61)
        X=X*vig*flick+g
        fo=min(ease(t/0.5),ease((DUR-t)/0.8)); X=X*fo
        p.stdin.write(np.clip(X,0,255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print(out,flush=True)
