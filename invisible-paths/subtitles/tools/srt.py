# srt.py NN : timed Persian subtitles (and the English ones) from the caption times of the film
import json,sys,re,os
n=sys.argv[1]; N=int(n); W='/tmp/w/'
def caps():
    out=[]; off=0.
    chs=([W+'meta.json']+[W+f'ep6/c{i:02d}.json' for i in range(2,11)]) if N==6 else [W+f'ep{N}/c0{i}.json' for i in range(1,10)]
    for f in chs:
        d=json.load(open(f)); out+=[(off+m['start']+a,off+m['start']+b,t) for m in d for a,b,t in m['caps']]; off+=sum(m['frames'] for m in d)/24
    return out
def split(t,lim=78):
    p=re.findall(r'[^.!?؟:]+(?:[.!?؟:]+[»"”]?\s*|$)',t); o=[]
    for s in p:
        if o and len(o[-1])+len(s)<=lim: o[-1]+=s
        else: o.append(s)
    q=[]
    for s in o:
        s=s.strip()
        while len(s)>lim+22:            # a long sentence: cut at a comma near the middle
            c=[m.end() for m in re.finditer(r'[،,؛;] ',s)]; c=[x for x in c if 20<x<len(s)-15] or [m.end() for m in re.finditer(' ',s)]
            k=min(c,key=lambda x:abs(x-len(s)/2)); q.append(s[:k].strip()); s=s[k:].strip()
        if s: q.append(s)
    return q
ts=lambda x:f'{int(x//3600):02d}:{int(x//60)%60:02d}:{int(x)%60:02d},{int(round(x*1000))%1000:03d}'
def cues(L,T,ix=False):
    o=[];J=[]
    for i,((a,b,_),t) in enumerate(zip(L,T)):
        b=b+.35; p=split(t); s=sum(len(x)+6 for x in p); x=a
        for q in p: y=x+(b-a)*(len(q)+6)/s; o.append((x,y,q)); J.append(i); x=y
    r=[(a,min(b,o[i+1][0]-.02) if i+1<len(o) else b,t) for i,(a,b,t) in enumerate(o)]
    return [(*c,j) for c,j in zip(r,J)] if ix else r
def write(f,C,rtl):
    g=lambda t:'\u202b'+t+'\u202c' if rtl else t
    open(f,'w',encoding='utf-8').write(''.join(f'{i+1}\n{ts(a)} --> {ts(b)}\n{g(t)}\n\n' for i,(a,b,t) in enumerate(C)))
if __name__=='__main__':
    L=caps(); T=[l.strip() for l in open(W+f'fa/{n}.txt',encoding='utf-8') if l.strip()]; print(n,len(L),'captions',len(T),'Persian lines')
    if len(L)!=len(T): sys.exit('not the same number')
    C=cues(L,T); os.makedirs(W+'fa/out',exist_ok=True); write(W+f'fa/out/{n}_fa.srt',C,True); write(W+f'fa/out/{n}_en.srt',cues(L,[t for _,_,t in L]),False); json.dump(C,open(W+f'fa/{n}_cues.json','w'),ensure_ascii=False)
    r=[(len(t)/(b-a),t) for a,b,t in C]; r.sort(reverse=True); print('cues',len(C),'fastest letters/s',[round(x[0],1) for x in r[:4]],r[0][1],'longest',max(len(t) for _,_,t in C),'end',ts(C[-1][1]),'overlap',sum(C[i][1]>C[i+1][0] for i in range(len(C)-1)))
