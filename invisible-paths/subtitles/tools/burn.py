# burn.py cues.json meta-captions -> .ass : Persian above the English caption, right to left
import json,sys
sys.path.insert(0,'/tmp/w/fa'); sys.argv=['x','06']+sys.argv[1:]
import srt
end=float(sys.argv[2]); L=srt.caps(); C=json.load(open('/tmp/w/fa/06_cues.json'))
t=lambda x:f'{int(x//3600)}:{int(x//60)%60:02d}:{x%60:05.2f}'
o='''[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: fa,Vazirmatn Medium,47,&H00DCEEF6,&H00FFFFFF,&H70100C08,&H80000000,0,0,0,0,100,100,0,0,1,1.6,1,2,150,150,92,-1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
for a,b,x in C:
    if a>=end: break
    e=[c for p,q,c in L if p-.01<=a<q+.4][0]; mv=92 if len(e)<=70 else 125
    o+=f'Dialogue: 0,{t(a)},{t(min(b,end))},fa,,0,0,{mv},,{{\\fad(150,150)}}\u202b{x}\u202c\n'
open('/tmp/w/fa/s.ass','w',encoding='utf-8').write(o)
