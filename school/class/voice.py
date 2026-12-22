"""voice.py N : speak lesson N -> N/voice.wav + N/times.json (Kokoro, voice A = af_heart)"""
import json,sys,numpy as np,soundfile as sf,onnxruntime as ort
from kokoro_onnx import Kokoro
from lessons import L
o=ort.SessionOptions(); o.intra_op_num_threads=1+(sys.argv[1]=='3')
k=Kokoro.from_session(ort.InferenceSession('/tmp/k/kokoro-v1.0.onnx',o,providers=['CPUExecutionProvider']),'/tmp/k/voices-v1.0.bin'); SR=24000; N=sys.argv[1]
out=[np.zeros(int(.6*SR),np.float32)]; n=len(out[0]); T=[]
def add(a):
    global n; out.append(a.astype(np.float32)); n+=len(a)
for name,key,items in L[int(N)]['segs']:
    seg=dict(name=name,key=key,start=n/SR,s=[],p=[])
    for i,s in enumerate(items):
        if isinstance(s,str):
            a,_=k.create(s,voice='af_heart',speed=.86,lang='en-us'); a=np.trim_zeros(np.where(abs(a)<1e-3,0,a)); seg['s'].append([n/SR,(n+len(a))/SR,s]); add(a); add(np.zeros(int((1.1 if i==len(items)-1 else .6)*SR)))
        else: seg['p'].append([n/SR,n/SR+s]); add(np.zeros(int(s*SR)))
    seg['end']=n/SR; T.append(seg)
add(np.zeros(int(1.5*SR))); sf.write(f'{N}/voice.wav',np.concatenate(out),SR); json.dump(dict(title=L[int(N)]['title'],segs=T,dur=n/SR),open(f'{N}/times.json','w'),indent=1); print(N,n/SR)
