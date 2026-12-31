import hashlib,json,numpy as np,soundfile as sf
from script import SC
SR=24000; t=0; i=0; buf=[]; meta=[]
for key,items in SC:
    st=t; caps=[]; prev=False
    for it in items:
        if not isinstance(it,str): t+=it; prev=False; continue
        if prev: t+=1.0
        a,_=sf.read('tts/'+hashlib.md5(it.encode()).hexdigest()[:12]+'.wav',dtype='float32'); i+=1
        buf.append((t,a)); caps.append([round(t-st,3),round(t-st+len(a)/SR,3),it]); t+=len(a)/SR; prev=True
    f=round((t-st)*24); t=st+f/24; meta.append(dict(key=key,start=st,frames=f,caps=caps))
v=np.zeros(int(t*SR)+SR,np.float32)
for s,a in buf: j=int(s*SR); v[j:j+len(a)]+=a
sf.write('voice.wav',v[:int(t*SR)],SR); json.dump(meta,open('meta.json','w'),indent=1)
print('TOTAL',t/60,[(m['key'],round(m['frames']/24,1)) for m in meta])
