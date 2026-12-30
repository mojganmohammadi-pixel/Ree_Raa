import sys,json,numpy as np,soundfile as sf,onnxruntime as ort
from concurrent.futures import ThreadPoolExecutor
from kokoro_onnx import Kokoro
from script10 import CH
ci=int(sys.argv[1]); cid,ctitle,SCN=CH[ci]; SC=[(k,it) for k,_,it in SCN]
so=ort.SessionOptions(); so.intra_op_num_threads=1
k=Kokoro.from_session(ort.InferenceSession('/tmp/w/k/kokoro-v1.0.onnx',so,providers=['CPUExecutionProvider']),'/tmp/w/k/voices-v1.0.bin')
SUB={"called kan":"kˈɔld kˈɑn","of kan":"ʌv kˈɑn","Kan is":"kˈɑn ɪz","kan":"kˈɑn","Cézanne's":"seɪzˈænz","Cézanne":"seɪzˈæn","Maurice":"mɔɹˈis","Merleau-Ponty":"mɛɹlˈoʊ pɔntˈi","Paul Valéry":"pˈɔl vˌæləɹˈi","tanren":"tˈɑnɹɛn","Arima Kihei":"ɑɹˈimə kihˈeɪ","Miyamoto":"mˌijəmˈoʊtoʊ","Harima":"hɑɹˈimə","Dokkodo":"dˌoʊkoʊdˈoʊ","Confucius":"kənfjˈuʃəs","Kan, and ken":"kˈɑn, ænd kˈɛn","yin and yang":"jˈɪn ænd jˈæŋ","Musashi":"musˈɑʃi","Jean-Luc Godard":"ʒˌɑn lˈuk ɡoʊdˈɑɹ","Godard":"ɡoʊdˈɑɹ","Louvre":"lˈuvɹə","Balthazar":"bˈæltəzˌɑɹ","Resnais":"ɹɛnˈeɪ","Alain":"ælˈæn","Marienbad":"mˈæɹiənbˌæd","Fellini":"fəlˈini","Federico":"fˌɛdəɹˈikoʊ","Amarcord":"ˌɑmɑɹkˈɔɹd","Tarkovsky":"tɑɹkˈɔfski","Andrei":"ɑndɹˈeɪ","Orson Welles":"ˈɔɹsən wˈɛlz","Rossellini":"ɹˌɔsəlˈini","Roberto":"ɹoʊbˈɛɹtoʊ","De Sica":"deɪ sˈikə","Vittorio":"vɪtˈɔɹioʊ","Umberto D":"umbˈɛɹtoʊ dˈi","Edmund":"ˈɛdmənd","L'Avventura":"lˌɑvɛntˈʊɹə","Pabst":"pˈɑpst","Lev":"lˈɛf","Kuleshov":"kˌulᵻʃˈɔf","Dreyer":"dɹˈaɪɚ","Theodor":"tˈeɪədɔɹ","Bresson":"bɹɛsˈɔn","Ingmar":"ˈɪŋmɑɹ","Bergman":"bˈɜɹɡmən","Dziga":"dzˈiɡə","Vertov":"vˈɛɹtɔf","Zeno":"zˈiːnoʊ","Elea":"ˈiːliə","Bergson":"bˈɛɹksən","Eisenstein":"ˈaɪzənstˌaɪn","Gance":"ɡˈɑns","Murnau":"mˈʊɹnaʊ","Griffith":"ɡɹˈɪfɪθ","Henri":"ˌɑnɹˈi","Gilles":"ʒˈil","Deleuze's":"dəlˈʊzᵻz","Deleuze":"dəlˈʊz","L'Eclisse":"leɪklˈiseɪ","Michelangelo":"mˌikəlˈændʒəloʊ","Antonioni":"ˌæntoʊniˈoʊni","Yasujiro":"jˌɑsudʒˈɪɹoʊ","Ozu":"ˈoʊzu","Plato's":"plˈeɪɾoʊz"}
import re
def ph(s):
    parts=re.split('('+'|'.join(map(re.escape,SUB))+')',s); out=''
    for p in parts:
        if p in SUB: out+=SUB[p]
        elif not p.strip(): out+=p
        else:
            m=re.match(r'(\s*)(.*?)(\s*)$',p,re.S); q=m[2]
            out+=(' ' if m[1] else '')+(q if not re.search(r'\w',q) else k.tokenizer.phonemize(q,'en-us'))+(' ' if m[3] else '')
    return out
SR=24000; n=0; meta=[]; t=0.0; buf=[]
for key,items in SC:
    st=t; caps=[]; prev=False
    for it in items:
        if isinstance(it,(int,float)): t+=it; prev=False; continue
        if prev: t+=0.75
        s=it
        for a_,b_ in {"1645":"sixteen forty-five","1945":"nineteen forty-five","'51":"Fifty-One","1643":"sixteen forty-three","1584":"fifteen eighty-four","1948":"nineteen forty-eight","1960":"nineteen sixty","1964":"nineteen sixty-four","1966":"nineteen sixty-six","1981":"nineteen eighty-one","1983":"nineteen eighty-three","1985":"nineteen eighty-five","1920":"nineteen twenty","1928":"nineteen twenty-eight","1987":"nineteen eighty-seven","1907":"nineteen oh-seven","1895":"eighteen ninety-five"}.items(): s=s.replace(a_,b_)
        p=ph(s); pass
        a,_=k.create(p,voice='af_heart',speed=.86,is_phonemes=True)
        nz=np.where(abs(a)>2e-3)[0]; a=a[nz[0]:nz[-1]+1]
        buf.append((t,a)); caps.append([round(t-st,3),round(t-st+len(a)/SR,3),it]); t+=len(a)/SR; prev=True
    f=round((t-st)*24); d=f/24; t=st+d
    meta.append(dict(key=key,start=st,frames=f,caps=caps))
v=np.zeros(int(t*SR)+SR,np.float32)
for s,a in buf: i=int(s*SR); v[i:i+len(a)]+=a
sf.write(cid+'.wav',v[:int(t*SR)],SR); json.dump(meta,open(cid+'.json','w'),indent=1)
print('TOTAL',t,[(m['key'],round(m['start']),round(m['frames']/24,1)) for m in meta])
