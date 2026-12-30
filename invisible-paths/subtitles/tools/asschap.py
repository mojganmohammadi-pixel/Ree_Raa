# asschap.py N: Persian subtitle layer for each chapter of film N (above the English caption, right to left). run inside epN
import sys,os,json; sys.path.insert(0,os.getcwd()); sys.path.insert(1,'/tmp/w/fa')
N=int(sys.argv[1]); n=f'{N:02d}'; sys.argv=['x',n]
import srt
from PIL import Image,ImageDraw,ImageFont
import importlib
F=importlib.import_module(f'film{N}'); d=ImageDraw.Draw(Image.new('L',(8,8))); f=F.IN(35,'Regular')
T=[l.strip() for l in open(f'/tmp/w/fa/{n}.txt',encoding='utf-8') if l.strip()]
t=lambda x:f'{int(x//3600)}:{int(x//60)%60:02d}:{x%60:05.2f}'
H='''[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: fa,Vazirmatn Medium,47,&H00DCEEF6,&H00FFFFFF,&H30100C08,&H70000000,0,0,0,0,100,100,0,0,1,2.6,1,2,150,150,92,-1
Style: paper,Vazirmatn Medium,47,&H001B1C1E,&H00FFFFFF,&H90D8E2E8,&HFF000000,0,0,0,0,100,100,0,0,1,1.4,0,2,150,150,92,-1
Style: name,Vazirmatn Light,60,&H00DCEEF6,&H00FFFFFF,&H90100C08,&H80000000,0,0,0,0,100,100,0,0,1,1,1,2,100,100,212,-1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
if N==6:
    import script6
    C=[('c01',[dict(D=m['frames']/24,t0=m['start'],cap=m['caps'],tone='paper' if m['key']=='ink' else 'cool') for m in json.load(open('/tmp/w/meta.json'))])]
else: C=[]
C+=[(c[0],F.load(c[0])[2]) for c in F.CH]
os.makedirs('/tmp/w/fa/ass',exist_ok=True); k=0; tw=0
for cid,ss in C:
    o=H; L=[]; P=[]; I=[]
    for S in ss:
        for a,b,e in S['cap']:
            fa=T[k]; k+=1
            if e.endswith('The Invisible Paths.'):
                a0=S['t0']+a+.6; b0=S['t0']+S['D']; end=cid==C[-1][0] and S is ss[-1]
                o+=f"Dialogue: 0,{t(a0)},{t(b0-(0 if end else .3))},name,,0,0,0,,{{\\fad(1400,{2900 if end else 1100})}}\u202b{fa.rstrip('.')}\u202c\n"; continue
            L.append((S['t0']+a,min(S['t0']+b,S['t0']+S['D']-.35),e)); P.append(fa); I.append(('paper' if S['tone']=='paper' else 'fa',len(F.wrap(d,e,f))))
    for a,b,x,i in srt.cues(L,P,True):
        st,nl=I[i]; tw+=1; o+=f'Dialogue: 0,{t(a)},{t(b)},{st},,0,0,{92+33*(nl-1)},,{{\\blur{0 if st=="paper" else 2}\\fad(150,150)}}\u202b{x}\u202c\n'
    open(f'/tmp/w/fa/ass/{n}_{cid}.ass','w',encoding='utf-8').write(o)
print(n,'chapters',len(C),'lines',k,'of',len(T),'cues',tw); assert k==len(T)
