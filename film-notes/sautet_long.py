import json,numpy as np,soundfile as sf,onnxruntime as ort,subprocess
from PIL import Image,ImageDraw,ImageFont
from kokoro_onnx import Kokoro
W,H,FPS=1920,1080,24
B='/mnt/project-files/instagram-antonioni/'
SER='/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf'; IN='/usr/share/fonts/opentype/inter/'
from PIL import ImageEnhance
def img(f,box=None):
    im=Image.open(B+f).convert('RGB'); im=im.crop(box) if box else im
    im=ImageEnhance.Color(im).enhance(0.8); r,g,b_=im.split()
    return Image.merge('RGB',(r.point(lambda v:min(255,v*1.04)),g,b_.point(lambda v:v*0.92)))
FS='film-notes/sautet-stills/'; HQ='coffee-cigarettes/hq-photos/'
IM={'A':img(FS+'a.jpg'),'B':img(FS+'b.jpg'),'BB':img(FS+'b.jpg',(250,120,600,370)),'C':img(FS+'c.jpg'),
'P7':img(HQ+'5757_HQ.jpg'),'P8':img(HQ+'5758_HQ.jpg'),'P1':img(HQ+'5761_HQ.jpg')}
S=[("","P1",["Claude Sautet does not look for philosophy in metaphysical silences,","like Tarkovsky or Béla Tarr.","He finds it in friendship, in regret, in lost time,","in the fragile, ordinary moments of life.","His cinema could be called an ethics of relationships.",4]),
("I.  THE THINGS OF LIFE  ·  1970","A",["Michel Piccoli and Romy Schneider.","A car accident. And in a few seconds, a whole life comes back,","not in order, but in pieces of memory.","Some moments find their true meaning only after we lose them.","It is close to Bergson's idea of lived time:","the past does not stay behind us. It returns.",4]),
("II.  CÉSAR AND ROSALIE  ·  1972","C",["Romy Schneider, Yves Montand and Sami Frey.","Love, freedom, jealousy,","and a love that cannot be turned into owning someone.","Thinking of Spinoza, we might ask:","does love become more grown up when we let the other be free?",4]),
("III.  VINCENT, FRANÇOIS, PAUL AND THE OTHERS  ·  1974","P7",["Yves Montand, Michel Piccoli, Gérard Depardieu.","Friendship, the crisis of middle age, failure,","and the distance between the image we have of ourselves,","and what life shows us.","Here we are close to Sartre and Camus:","a person facing their own choices, and their own limits.",4]),
("IV.  A HEART IN WINTER  ·  1992","B",["Emmanuelle Béart, Daniel Auteuil and André Dussollier.","A man closed to his own feelings.","A woman who wants to come near his inner world.","And something between them, made of silence and doubt.","With Levinas, we remember that the other can never be fully known.","Can we love someone we cannot come close to?",5]),
("V.  NELLY AND MONSIEUR ARNAUD  ·  1995","P8",["Michel Serrault and Emmanuelle Béart.","Two people from two generations.","One is looking back at his life. The other is building a new one.","Loneliness, time, passing on what we have lived,","and a bond that has no simple name.",4]),
("WHY SAUTET?","C",["Three ideas stay with me.","Time: people do not live in the past,","but the past lives in what they do today.","Relationship: the other can never be fully known, or owned.","Loneliness: even in the busiest room, each person carries a private world.","And in many of his films, the music of Philippe Sarde speaks where the characters cannot.",4]),
("","A",["Perhaps loneliness is not the absence of the other.","Perhaps it is our inability to cross the distance","between two human worlds.",5]),
("","P1",["If you watch only one tonight,","let it be A Heart in Winter.",4])]
SAY={'Sautet':'Sohtay','Béla Tarr':'Bayla Tar','César':'Sayzar','Montand':'Montahn','Sami Frey':'Sammy Fray','FRANÇOIS':'Fransswah','François':'Fransswah','Vincent':'Vansahn','Gérard Depardieu':'Zherar Dehpardyuh','Camus':'Kahmoo','Béart':'Bay-ar','Auteuil':'Oh-toy','André Dussollier':'Ondray Doosollyay','Levinas':'Levvinahs','Monsieur Arnaud':'Mussyuh Arno','Serrault':'Sehro','Philippe Sarde':'Feeleep Sard','Piccoli':'Peekolee'}
def spoken(x):
    for a_,b2 in SAY.items(): x=x.replace(a_,b2)
    return x
k=Kokoro.from_session(ort.InferenceSession('/tmp/k/kokoro-v1.0.onnx',providers=['CPUExecutionProvider']),'/tmp/k/voices-v1.0.bin'); SR=24000
def tts(s):
    a,_=k.create(spoken(s),voice='af_heart',speed=.86,lang='en-us'); return np.trim_zeros(np.where(abs(a)<1e-3,0,a)).astype(np.float32)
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
subprocess.run(['ffmpeg','-v','error','-y','-i','voice.wav','-i','/mnt/project-files/instagram-antonioni/songs/Lumiere dans la penombre.mp3','-filter_complex',f'[1:a]atrim=0:{TOTAL},asetpts=PTS-STARTPTS,volume=0.18,afade=t=in:d=2,afade=t=out:st={TOTAL-4}:d=4[m];[0:a]aresample=44100,volume=1.6[v];[v][m]amix=inputs=2:duration=first:normalize=0[a]','-map','[a]','-ar','44100','mix.wav'],check=True)
print('TOTAL',TOTAL)
# visuals
IW,IH=1280,720; X0,Y0=(W-IW)//2,90
fs=ImageFont.truetype(SER,46); fh=ImageFont.truetype(IN+'Inter-ExtraLight.otf',21); fbig=ImageFont.truetype(SER,64)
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
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-crf','22','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac','-b:a','192k','-shortest','sautet_long.mp4'],stdin=subprocess.PIPE)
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
