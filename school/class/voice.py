"""Speak script.json sentence by sentence -> voice.wav + times.json.  Run with the kokoro venv."""
import json,sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('/tmp/k/kokoro-v1.0.onnx','/tmp/k/voices-v1.0.bin'); SR=24000; out=[np.zeros(int(.6*SR),np.float32)]; T=[]; n=len(out[0])
for name,ss in json.load(open('script.json')):
    seg={'name':name,'start':n/SR,'s':[]}
    for s in ss:
        a,_=k.create(s,voice=sys.argv[1],speed=.88,lang='en-us'); a=np.trim_zeros(np.where(abs(a)<1e-3,0,a)).astype(np.float32)
        seg['s'].append([n/SR,(n+len(a))/SR,s]); g=np.zeros(int((.95 if s is ss[-1] else .5)*SR),np.float32); out+=[a,g]; n+=len(a)+len(g)
    seg['end']=n/SR; T.append(seg)
out.append(np.zeros(int(1.2*SR),np.float32)); sf.write('voice.wav',np.concatenate(out),SR); json.dump({'segs':T,'dur':n/SR+1.2},open('times.json','w'),indent=1); print(n/SR+1.2)
