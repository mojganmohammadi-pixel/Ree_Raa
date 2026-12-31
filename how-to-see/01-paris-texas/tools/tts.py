import os,hashlib,sys,re,json,numpy as np,soundfile as sf,onnxruntime as ort
from kokoro_onnx import Kokoro
from script import SC
W,N=int(sys.argv[1]),int(sys.argv[2])
so=ort.SessionOptions(); so.intra_op_num_threads=1
k=Kokoro.from_session(ort.InferenceSession('/tmp/k/kokoro-v1.0.onnx',so,providers=['CPUExecutionProvider']),'/tmp/k/voices-v1.0.bin')
SUB={"Wim Wenders":"vˈɪm vˈɛndɚz","Wenders":"vˈɛndɚz","Müller's":"mˈʊlɚz","Müller":"mˈʊlɚ","Nastassja":"nəstˈɑsjə","Kinski":"kˈɪnski","Ry Cooder":"ɹˈaɪ kˈudɚ","Cooder's":"kˈudɚz","Cooder":"kˈudɚ","Palme d'Or":"pˈɑlm dˈɔɹ","Cannes":"kˈæn","Canción Mixteca":"kɑnsjˈoʊn mistˈɛkə","Emmanuel Levinas":"ɪmˈænjuəl lˈɛvɪnˌɑs","Eggert":"ˈɛɡɚt","Denby":"dˈɛnbi"}
NUM={"1945":"nineteen forty-five","1984":"nineteen eighty-four","1956":"nineteen fifty-six","1927":"nineteen twenty-seven","Super 8":"super eight","E flat":"E-flat","L. M. Kit":"L M Kit","“":"","”":""}
def ph(s):
    for a,b in NUM.items(): s=s.replace(a,b)
    out=''
    for p in re.split('('+'|'.join(map(re.escape,SUB))+')',s):
        if p in SUB: out+=SUB[p]
        elif not p.strip(): out+=p
        else:
            m=re.match(r'(\s*)(.*?)(\s*)$',p,re.S); q=m[2]
            out+=(' ' if m[1] else '')+(q if not re.search(r'\w',q) else k.tokenizer.phonemize(q,'en-us'))+(' ' if m[3] else '')
    return out
i=0
for key,items in SC:
    for it in items:
        if isinstance(it,str):
            fn='tts/'+hashlib.md5(it.encode()).hexdigest()[:12]+'.wav'
            if i%N==W and not os.path.exists(fn):
                a,_=k.create(ph(it),voice='af_heart',speed=.88,is_phonemes=True)
                nz=np.where(abs(a)>2e-3)[0]; sf.write(fn,a[nz[0]:nz[-1]+1],24000)
            i+=1
