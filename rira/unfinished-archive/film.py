import numpy as np,base64,subprocess,sys,json
from PIL import Image,ImageFilter,ImageDraw,ImageOps
from concurrent.futures import ProcessPoolExecutor
rng=np.random.default_rng(7);W,H=1080,1920;x0,y0,x1,y1=110,430,970,1230;w,h=x1-x0,y1-y0;FPS=30;N=510
def noise(a,b,s): return np.asarray(Image.fromarray(rng.integers(0,255,(max(2,b//s),max(2,a//s)),dtype=np.uint8)).resize((a,b),Image.BICUBIC),dtype=np.float32)/255-.5
def paper(a,b,c):
    n=noise(a,b,2)*7+noise(a,b,9)*7+noise(a,b,160)*12
    f=np.asarray(Image.fromarray(rng.integers(0,255,(b,max(2,a//14)),dtype=np.uint8)).resize((a,b),Image.BILINEAR),dtype=np.float32)/255-.5
    return Image.fromarray(np.clip(np.array(c)+(n+f*7)[...,None],0,255).astype(np.uint8))
base=paper(W,H,(226,217,199));pen=Image.new('L',(W,H),0);d=ImageDraw.Draw(pen)
for a,b in (((x0-14,y0),(x1+16,y0+2)),((x0,y0-16),(x0+1,y1+12)),((x1,y0-12),(x1-2,y1+14)),((x0-12,y1),(x1+14,y1-1))): d.line([a,b],fill=105,width=2)
base.paste((70,64,58),(0,0),pen.filter(ImageFilter.GaussianBlur(.7)))
src=ImageOps.exif_transpose(Image.open('/tmp/w/img/road04.jpg')).convert('L');src=ImageOps.autocontrast(ImageOps.fit(src,(int(w*1.06),int(h*1.06)),Image.LANCZOS,centering=(.5,.7)),1)
src=ImageOps.colorize(src,(20,18,17),(236,228,212),(122,114,104))
def photo(z):
    a,b=src.width*z/1.06,src.height*z/1.06;c=(src.width/2,src.height/2);k=1.06/z
    return src.transform((w,h),Image.AFFINE,(k*w/(w) if 0 else src.width/(w*z),0,c[0]-src.width/(2*z),0,src.height/(h*z),c[1]-src.height/(2*z)),Image.BICUBIC)
xs=np.arange(w);t_=xs/w
walk=lambda a,s:np.interp(xs,np.linspace(0,w,w//s),rng.normal(0,1,w//s))*a
edge=h*(.72-.52*t_**1.15)+walk(11,60)+walk(5,18)+walk(2.4,5);lip=edge-(9+np.abs(walk(9,40))+np.abs(walk(4,9)))
up2=lip+2;yy=np.arange(h)[:,None]
M=lambda a:Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
lowm=M(yy-lip[None]);lowp=M(yy-edge[None]);upm=M(up2[None]-yy);white=paper(w,h,(247,243,234))
def shadow(mask,op=.5):
    s=Image.new('L',(W//4,H//4),0);s.paste(mask.resize((w//4,h//4)),((x0+7)//4,(y0+12)//4));return s.filter(ImageFilter.GaussianBlur(3.3)).resize((W,H),Image.BILINEAR).point(lambda v:int(v*op))
shf=shadow(Image.new('L',(w,h),255));shl=shadow(lowm)
def tape(ang,L=170,B=50):
    p=np.full((B,L),150,np.uint8)
    for y in range(B): p[y,:rng.integers(0,5)]=0;p[y,L-rng.integers(1,5):]=0
    al=Image.fromarray(p).rotate(ang,expand=True,resample=Image.BICUBIC);return paper(*al.size,(214,186,122)),al
tp=[(tape(58),x1-10,y0+165),(tape(42),x0+22,y1-28)]
T=json.load(open('t.json'));TX={k:(Image.open(f'{k}.png').crop(b),b[:2]) for k,b in T.items()}
ease=lambda v:(lambda u:u*u*(3-2*u))(min(1,max(0,v)))
def comp(z,s):  # s: seconds; tear 3.0-4.3, lift 4.2-6.6
    f=base.copy();tear=ease((s-3)/1.3);lift=ease((s-4.2)/2.4);ph=photo(z)
    if lift<1:
        f.paste((52,42,32),(0,0),shf.point(lambda v:int(v*(1-lift)))) ;f.paste((52,42,32),(0,0),shl.point(lambda v:int(v*lift)))
    else: f.paste((52,42,32),(0,0),shl)
    if tear<=0: f.paste(ph,(x0,y0))
    else:
        cut=int(tear*w)
        lm=np.asarray(lowm).copy();lp=np.asarray(lowp).copy();um=np.asarray(upm).copy()
        lp[:,cut:]=255;lm[:,cut:]=255;um[:,cut:]=0
        if lift<1:
            pc=ph.convert('RGBA');pc.putalpha(Image.fromarray((um*(1-lift)**1.3).astype(np.uint8)))
            if lift>0:
                pc=pc.rotate(5*lift,resample=Image.BICUBIC,expand=True)
        f.paste(white,(x0,y0),Image.fromarray(lm));f.paste(ph,(x0,y0),Image.fromarray(lp))
        if lift<1:
            dx=(pc.width-w)//2;dy=(pc.height-h)//2;o=int(-3*tear-150*lift);f.paste(pc,(x0-dx-int(30*lift),y0-dy+o),pc)
    for (c,a),cx,cy in tp: f.paste(c,(cx-a.width//2,cy-a.height//2),a)
    return f
def txt(f,k,o):
    if o<=0:return
    im,p=TX[k];a=im.getchannel('A').point(lambda v:int(v*o));f.paste(im.convert('RGB'),p,a)
def frame(i):
    s=i/FPS;f=comp(1.06-.06*ease(s/3.2),s);out=ease((s-15.3)/1.5)
    if out>0: f=Image.blend(f,comp(1.06,0),out)
    txt(f,'head',1);txt(f,'l1',1)
    for k,a in (('never',6.2),('l2',7.8),('l3',9.2),('l4',10.8),('foot',12.4)): txt(f,k,ease((s-a)/1.1)*(1-out))
    return f
def part(r):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-threads','1',f'p{r}.mp4'],stdin=subprocess.PIPE)
    for i in range(r*N//4,(r+1)*N//4): p.stdin.write(frame(i).tobytes())
    p.stdin.close();p.wait()
if __name__=='__main__':
    if sys.argv[1]=='test':
        o=Image.new('RGB',(8*300,534))
        for j,s in enumerate((0,3.6,4.9,5.7,7.2,9.8,14,16)): o.paste(frame(int(s*30)).resize((296,526)),(j*300,4))
        o.save('test.jpg');frame(14*30).save('still.jpg',quality=90)
    else:
        with ProcessPoolExecutor(4) as e:list(e.map(part,range(4)))
        open('l.txt','w').write(''.join(f"file 'p{r}.mp4'\n" for r in range(4)))
        subprocess.run('ffmpeg -v error -y -f concat -i l.txt -i archive001.wav -c:v copy -c:a aac -b:a 192k -movflags +faststart -t 17 archive-001.mp4',shell=True,check=True)
