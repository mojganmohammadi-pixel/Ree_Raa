import sys,subprocess
from lib import *
import sc1
FN=dict(sc1.S1)
try:
    import sc2; FN.update(sc2.S2)
except ModuleNotFoundError as e:
    if 'sc2' not in str(e): raise
M=json.load(open('meta.json')); NAMES={'1':'THE COMMA','2':'A MAN WALKS','3':'NO ENDING','4':'THE DISTANCE','5':'RED, GREEN, BLUE','6':'ONE STRING','7':'THE BODY','8':'THE MIRROR','9':'AGAINST THE FILM','10':'THE OPEN SPACE'}
cur='0'; LS={}
for m in M:
    if m['key'][0]=='L' and m['key'][1:].isdigit(): cur=m['key'][1:]
    LS[m['key']]=cur
def frame(m,f):
    k=m['key']; t=f/24; d=m['frames']/24
    if k[0]=='L' and k[1:].isdigit(): im,sk=sc1.lesson(m,t,d)
    elif k[0]=='T' and k[1:].isdigit(): im,sk=sc1.task(m,t,d)
    else: im,sk=FN[k](m,t,d)
    if m['caps']: im=cv2.multiply(im,SH3,scale=1/255.)
    im=finish(im,round(m['start']*24)+f); a=sc1.fr(t,d,.3,.25); im=mul(im,a)
    if LS[k]!='0' and not k[1:].isdigit() and k not in('end','red','against'): T(im,f'LESSON {LS[k]}   {NAMES[LS[k]]}',70,56,CR,.72*a,'Medium',19,'lm',4)
    caps(im,m,t,sk); return im
if __name__=='__main__':
    if sys.argv[1]=='still': # still key frac...
        out=[]
        for a in sys.argv[2:]:
            k,*fs=a.split(':'); m=[x for x in M if x['key']==k][0]
            for q in fs: out.append(cv2.resize(frame(m,int(float(q)*(m['frames']-1))),(960,540),interpolation=cv2.INTER_AREA))
        n=2 if len(out)<=4 else 3; rows=[np.hstack(out[i:i+n]+[np.zeros_like(out[0])]*(n-len(out[i:i+n]))) for i in range(0,len(out),n)]
        Image.fromarray(np.vstack(rows)).resize((n*640,len(rows)*360)).save('/tmp/pt/still.png')
    else:
        keys=sys.argv[2:]; 
        for k in keys:
            m=[x for x in M if x['key']==k][0]
            p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-c:v','libx264','-preset','fast','-crf','15','-threads','1','-pix_fmt','yuv420p','-g','48','-x264-params','keyint=48:scenecut=0',f'parts/{k}.mp4.tmp.mp4'],stdin=subprocess.PIPE)
            for f in range(m['frames']): p.stdin.write(frame(m,f).tobytes())
            p.stdin.close(); assert p.wait()==0
            import os; os.replace(f'parts/{k}.mp4.tmp.mp4',f'parts/{k}.mp4')
