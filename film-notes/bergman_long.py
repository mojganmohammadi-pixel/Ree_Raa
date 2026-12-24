import json,numpy as np,soundfile as sf,onnxruntime as ort,subprocess
from PIL import Image,ImageDraw,ImageFont
from kokoro_onnx import Kokoro
W,H,FPS=1920,1080,24
B='/mnt/project-files/instagram-antonioni/film-notes/bergman-stills/'
SER='/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf'; IN='/usr/share/fonts/opentype/inter/'
def img(f,box=None):
    im=Image.open(B+f).convert('L').convert('RGB'); return im.crop(box) if box else im
IM={'A':img('a.jpg'),'AF':img('a.jpg',(40,150,540,442)),'AL':img('a.jpg',(40,60,420,512)),'AR':img('a.jpg',(400,40,780,492)),'AR2':img('a.jpg',(330,100,800,374)),
'S1':img('5787.jpg'),'S2':img('5788.jpg',(0,90,828,573)),'S3':img('5789.jpg',(0,450,828,933)),'S4':img('5790.jpg',(0,40,828,523))}
# sections: (heading, key, [sentences or pause seconds])
S=[("","AF",["Why does Bergman stay so long on a face?",4]),
("I.  THE FACE","A",["Most films use a face to tell us what is happening.","Bergman does the opposite.","He uses what is happening, to show us a face.",3]),
("I.  THE FACE","AL",["He often spoke of the human face as the great subject of cinema.","Not a detail of the story,","but its landscape.",4]),
("II.  THE LIGHT","S1",["For many years he worked with the cinematographer Sven Nykvist.","Nykvist loved simple, soft light.","Light that falls slowly on the skin,","as if it, too, were listening.",4]),
("III.  PERSONA","AR2",["In Persona, made in 1966, an actress, Elisabet, stops speaking.","Her nurse, Alma, talks to fill the silence.","She confesses, she waits, she watches.",3]),
("III.  PERSONA","AR",["And slowly the two faces begin to merge,","until we are not sure whose face we are looking at.",5]),
("IV.  THE OTHER","S2",["For the philosopher Emmanuel Levinas, the face of another person speaks to us before any word.","It asks us something simple, and very hard:","not to look away.",4]),
("V.  TIME","S4",["Gilles Deleuze called the close-up an image of affect.","Not a part of something bigger,","but a feeling, made visible.","When Bergman holds a close-up, time slows down,","and we begin to feel it from the inside.",5]),
("","S3",["So why does Bergman stay so long on a face?","Perhaps because he is waiting, like us,","for it to say what words cannot.",4]),
("","AF",["And you?","What does your face say, when you say nothing?",5])]
k=Kokoro.from_session(ort.InferenceSession('/tmp/k/kokoro-v1.0.onnx',providers=['CPUExecutionProvider']),'/tmp/k/voices-v1.0.bin'); SR=24000
def tts(s):
    a,_=k.create(s,voice='af_heart',speed=.86,lang='en-us'); return np.trim_zeros(np.where(abs(a)<1e-3,0,a)).astype(np.float32)
t=1.0; voice=[]; shots=[]; subs=[]
for head,key,items in S:
    st=t
    for it in items:
        if isinstance(it,str):
            a=tts(it); voice.append((t,a)); subs.append((t,t+len(a)/SR+0.3,it)); t+=len(a)/SR+0.7
        else: t+=it
    shots.append((st,t,key,head))
ENDC=7.0; TOTAL=t+ENDC
buf=np.zeros(int(TOTAL*SR)+SR,np.float32)
for st,a in voice: i=int(st*SR); buf[i:i+len(a)]+=a
sf.write('voice.wav',buf[:int(TOTAL*SR)],SR)
subprocess.run(['ffmpeg','-v','error','-y','-i','voice.wav','-i','/mnt/project-files/instagram-antonioni/songs/Erosion of Silence.mp3','-filter_complex',f'[1:a]atrim=0:{TOTAL},asetpts=PTS-STARTPTS,volume=0.2,afade=t=in:d=2,afade=t=out:st={TOTAL-4}:d=4[m];[0:a]aresample=44100,volume=1.6[v];[v][m]amix=inputs=2:duration=first:normalize=0[a]','-map','[a]','-ar','44100','mix.wav'],check=True)
print('TOTAL',TOTAL)
# visuals
IW,IH=1280,720; X0,Y0=(W-IW)//2,90
fs=ImageFont.truetype(SER,46); fh=ImageFont.truetype(IN+'Inter-ExtraLight.otf',22); fbig=ImageFont.truetype(SER,64)
def textimg(s,font,col=(232,226,214),tr=0):
    im=Image.new('L',(W,120),0); d=ImageDraw.Draw(im)
    if tr:
        w=sum(d.textlength(c,font=font) for c in s)+tr*(len(s)-1); x=(W-w)/2
        for c in s: d.text((x,30),c,font=font,fill=255); x+=d.textlength(c,font=font)+tr
    else: d.text(((W-d.textlength(s,font=font))/2,30),s,font=font,fill=255)
    return np.asarray(im,np.float32)[...,None]/255
SUBT=[textimg(s,fs) for _,_,s in subs]; HEADT={h:textimg(h,fh,tr=6) for _,_,_,h in shots if h}
pre={}
def shotframe(key,u):
    im=IM[key]; iw,ih=im.size; s=max(IW/iw,IH/ih)*(1.04+0.06*u); cw,ch=IW/s,IH/s
    cx,cy=iw/2,ih/2; box=(cx-cw/2,cy-ch/2,cx+cw/2,cy+ch/2)
    return np.asarray(im.resize((IW,IH),Image.BILINEAR,box=box),np.float32)
CREAM=np.array([232,226,214],np.float32)
endt1=textimg("A film and music by Reeraa",fbig); endt2=textimg("SILENCE IN FRAMES  ·  NOTES ON CINEMA",fh,tr=6)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-crf','22','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac','-b:a','192k','-shortest','bergman_long.mp4'],stdin=subprocess.PIPE)
rng=np.random.default_rng(3)
for n in range(int(TOTAL*FPS)):
    t=n/FPS; fr=np.zeros((H,W,3),np.float32)+12
    if t<shots[-1][1]:
        i=next(j for j,s in enumerate(shots) if s[0]<=t<s[1]) if t>=shots[0][0] else 0
        st,en,key,head=shots[i]; u=(t-st)/(en-st) if t>=st else 0
        reg=shotframe(key,u)
        a=min(1,(t-st)/1.2) if t>=st else 0
        if en-t<0.8: a*=max(0,(en-t)/0.8)
        fr[Y0:Y0+IH,X0:X0+IW]=12+(reg-12)*a
        if head:
            ha=a; L=HEADT[head]; fr[20:140]=fr[20:140]*(1-L*ha*0.8)+CREAM*L*ha*0.8
        for j,(s0,s1,_) in enumerate(subs):
            if s0-0.2<=t<=s1+0.2:
                sa=min(1,(t-s0+0.2)/0.3)*min(1,(s1+0.2-t)/0.3); L=SUBT[j]
                fr[Y0+IH+30:Y0+IH+150]=fr[Y0+IH+30:Y0+IH+150]*(1-L*sa)+CREAM*L*sa
    else:
        u=t-shots[-1][1]; a=min(1,u/1.2)*min(1,(ENDC-u)/1.5)
        fr[430:550]=fr[430:550]*(1-endt1*a)+CREAM*endt1*a; fr[560:680]=fr[560:680]*(1-endt2*a*0.7)+CREAM*endt2*a*0.7
    fr+=rng.normal(0,2.5,(H,W,1)).astype(np.float32)
    enc.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
json.dump(dict(shots=shots,subs=[(a,b,c) for a,b,c in subs],TOTAL=TOTAL),open('times.json','w'))
