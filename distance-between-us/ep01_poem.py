import sys,glob,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance,ImageOps
OUT=sys.argv[1]
SONG='/tmp/sp/plage128.wav'
W,H,FPS=1080,1920,24
SER='/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf'
THIN='/usr/share/fonts/opentype/inter/Inter-ExtraLight.otf'
def src(n): return glob.glob(f'/tmp/sp/src/*{n}*')[0]
# cards: (lines, seconds)
C=[
 (["I do not begin anywhere.","Before me, something is already flowing:"],6.5),
 (["a river in the veins of stone,","a wind in the memory of a tree,"],6),
 (["and a light that, without knowing,","passes through the window."],6),
 (["I am one of its faces too;","a change in the body of one substance,"],6.5),
 (["a moment of nature","that has taken my shape."],5.5),
 (["Sometimes I think I am separate,","with the borders I have drawn","between body and world,"],7),
 (["with the names I have given my desires,","with a sorrow I believe","is mine alone."],7),
 (["But something in me","comes from before me:","the wish to stay,"],6.5),
 (["the unknowing insistence of every particle","to go on being itself."],6.5),
 (["The window is open.","The air moves the curtain.","The coffee slowly grows cold."],7),
 (["The tree, careless of the names of seasons,","pushes its roots on in the dark."],7),
 (["None of them is outside the other."],4.5),
 (["Even the distance I see between me and the world","may be only another shape","of belonging together."],8),
 (["Where is freedom?","In the moment I want something?"],5.5),
 (["Or in the causes that, before my wanting,","met each other in the dark?"],6.5),
 (["I pass through causes,","through the body's touch on thought,","and thought's on the body,"],7),
 (["through the meeting of two forces,","each changing the other."],6),
 (["And the world,","without looking at me,","goes on in me."],8),
]
INTRO=6.0; OUTRO=5.0
# photo for each card index range
PH=[('5854',0,3),('5858',3,5),('5855',5,9),('5856',9,13),('5854',13,18)]
starts=[];t=INTRO
for l,d in C: starts.append(t); t+=d
DUR=t+OUTRO
def trim(im):
    a=np.asarray(im.convert('L')).astype(float)
    r=np.where(a.mean(1)>14)[0]; c=np.where(a.mean(0)>14)[0]
    return im.crop((c[0]+3,r[0]+3,c[-1]-2,r[-1]-2))
def grade(im):
    g=ImageOps.autocontrast(ImageOps.grayscale(im),cutoff=0.5)
    g=g.point(lambda v:int(10+v*0.92))
    return Image.merge('RGB',[g.point(lambda v:min(255,v+3)),g,g.point(lambda v:int(v*0.95))])
shots=[]
for n,a,b in PH:
    t0=INTRO if a==0 else starts[a]; t1=starts[b] if b<len(C) else DUR
    im=grade(trim(Image.open(src(n)).convert('RGB')))
    s=W*1.12/im.width; im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,40,2))
    shots.append((t0 if a else 0,t1,im))
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
fade=np.ones((H,1,1),np.float32)
rng=np.random.default_rng(3); grain=[rng.normal(0,6,(H//2,W//2)).astype(np.float32) for _ in range(8)]
fL=ImageFont.truetype(SER,44); fT=ImageFont.truetype(SER,76); fH=ImageFont.truetype(THIN,24); fS=ImageFont.truetype(THIN,26)
def tw(d,t,f): return d.textlength(t,font=f)
def frame_shot(im,tt,dur,i):
    z=1.0-0.06*(tt/dur); ph=min(im.height/1.12, 1450)
    bw,bh=W*z,ph*z
    cx=im.width/2+((i%2)*2-1)*20*(tt/dur); cy=im.height/2
    p=im.resize((W,int(ph)),Image.BILINEAR,box=(cx-bw/2,cy-bh/2,cx+bw/2,cy+bh/2))
    fr=Image.new('RGB',(W,H),(10,10,10)); y0=170; fr.paste(p,(0,y0))
    A=np.asarray(fr).astype(np.float32)
    yy=np.arange(H)[:,None,None]; top=np.clip((yy-y0)/120,0,1); bot=np.clip((y0+ph-yy)/260,0,1)
    m=np.minimum(top,bot); A=A*m+10*(1-m); return A
nF=int(DUR*FPS)
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
 '-ss','0','-t',str(DUR),'-i',SONG,'-filter:a',f'anull',
 '-c:v','libx264','-crf','24','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
cache={}
for f in range(nF):
    t=f/FPS
    X=None
    for i,(a,b,im) in enumerate(shots):
        XF=1.5
        if a-XF/2<=t<=b+XF/2:
            w=min(ease((t-(a-XF/2))/XF) if i else 1, ease(((b+XF/2)-t)/XF) if i<len(shots)-1 else 1)
            S=frame_shot(im,max(0,t-a+XF/2),b-a+XF,i)*w
            X=S if X is None else X+S
    fr=Image.fromarray(np.clip(X,0,255).astype(np.uint8)); d=ImageDraw.Draw(fr,'RGBA')
    a=min(ease(t/1.0),ease((INTRO-0.3-t)/0.8))
    if a>0:
        hd='T H E   D I S T A N C E   B E T W E E N   U S'
        d.text(((W-tw(d,hd,fH))/2,1530),hd,font=fH,fill=(225,222,214,int(200*a)))
        d.text(((W-tw(d,'01 / 09',fH))/2,1570),'01 / 09',font=fH,fill=(200,196,188,int(170*a)))
        d.text(((W-tw(d,'Faces Without Names',fT))/2,1630),'Faces Without Names',font=fT,fill=(240,236,226,int(255*a)))
        st='in the margin of Baruch Spinoza'
        d.text(((W-tw(d,st,fS))/2,1740),st,font=fS,fill=(190,186,178,int(210*a)))
    for k,(lines,du) in enumerate(C):
        s0=starts[k]; a=min(ease((t-s0)/0.9),ease((s0+du-0.2-t)/0.7))
        if a<=0: continue
        y=1560 if len(lines)==3 else 1590
        for j,l in enumerate(lines):
            ff=fL
            while tw(d,l,ff)>W-100: ff=ImageFont.truetype(SER,ff.size-2)
            d.text(((W-tw(d,l,ff))/2,y+j*64),l,font=ff,fill=(236,232,222,int(255*a)))
    a=ease((t-(DUR-OUTRO+0.5))/1.2)
    if a>0:
        for j,l in enumerate(['words, images and music','Reeraa']):
            ff=fS if j==0 else fT
            d.text(((W-tw(d,l,ff))/2,1600+j*50),l,font=ff,fill=(220,216,206,int(230*a)))
    A=np.asarray(fr).astype(np.float32)+np.kron(grain[f%8],np.ones((2,2),np.float32))[...,None]
    A*=min(1,ease(t/0.8),ease((DUR-t)/1.0))
    p.stdin.write(np.clip(A,0,255).astype(np.uint8).tobytes())
p.stdin.close();p.wait();print(OUT,DUR)
