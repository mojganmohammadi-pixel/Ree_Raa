# Episode 4. Words come from scripts/04.md; here every group of paragraphs gets its picture. (key,(picture,params),how many paragraphs,{paragraph: extra silence before it})
import re,os
MD=open(os.path.expanduser('~/rr/invisible-paths/scripts/04.md')).read().split('\n## Pictures')[0]
TX=[[x for x in ch.split('\n') if x.strip()][1:] for ch in MD.split('\n## ')[1:]]
PLAN=[
("c01","One light",[
 (("light",dict(d=(0,0))),3,2.8),(("room",dict(w=(0,1))),4,0),(("clip",dict(k="rainD")),2,0),(("light",dict(d=(0,.12),title=1)),2,.8)]),
("c02","Twenty-one lines",[
 (("page",dict(lines=7)),3,4.8),(("slow",dict(k="pondA")),2,0),(("mountain",dict(light=.5,pan=1,seed=51)),1,0),(("stroke",dict(rate=.5,start=3)),3,0),(("lamps",{}),2,0)]),
("c03","What he put down",[
 (("cup",dict(a=1,b=1)),2,4.8),(("clip",dict(k="driveC")),1,0),(("floor",dict(drift=1)),1,0),(("threads",dict(m=0)),3,0),
 (("water",dict(env="window",swell="wake",drops=[1.0,7.0])),2,0),(("clip",dict(k="driveB")),1,0),(("threads",dict(m=1)),1,0)]),
("c04","The line about the gods",[
 (("mountain",dict(light=.6,pan=1,seed=55,walk=1)),2,4.8),(("still",{}),2,0),(("shadow",dict(n=1,water=1)),2,0),(("clip",dict(k="lakeA")),2,0),
 (("path",dict(grow=.6)),2,0),(("lean",dict(m=0)),1,0),(("cave",dict(night=1)),1,0),(("tree",{}),1,0)]),
("c05","Two kinds of alone",[
 (("room",dict(w=(0,0))),2,4.8),(("clip",dict(k="rainB")),1,0),(("two",{}),2,0),(("room",dict(w=(0,.1),walk=1)),1,0),(("room",dict(w=(.1,1))),1,0),
 (("branch",{}),1,0),(("mountain",dict(light=.55,pan=-1,seed=57)),1,0),(("cup",dict(a=.75,b=1)),1,0)]),
("c06","The line about love",[
 (("page",dict(lines=3)),3,4.8),(("mountain",dict(light=.55,pan=1,seed=17)),2,0),(("slow",dict(k="pondD")),2,0),(("bench",dict(g=(0,.6))),3,0),
 (("path",dict(grow=.5)),1,0),(("station",{}),1,0),(("bench",dict(g=(.4,1))),1,0),(("lean",dict(m=1)),1,0)]),
("c07","His own words",[
 (("stroke",dict(rate=.3)),2,4.8),(("turn",dict(m=0)),2,0),(("cup",dict(a=1,b=1)),1,0),(("aperture",dict(k="lakeA")),2,0),(("clip",dict(k="driveC")),1,0),(("turn",dict(m=1)),3,0)]),
("c08","No regret",[
 (("still",dict(stone=1)),1,4.8),(("room",dict(w=(-.35,-.35),guest=1)),3,0),(("feed",dict(v=0)),1,0),(("room",dict(w=(.45,.8),guest=2)),1,0),
 (("stroke",dict(rate=.5,start=5)),1,0),(("path",dict(grow=1)),1,0),(("cup",dict(a=.9,b=1)),1,0)]),
("c09","The door",[
 (("light",dict(d=(.35,.95))),2,4.8),(("door",dict(o=(.0,.10))),2,0),(("clip",dict(k="lakeA")),2,0),(("sheets",dict(phase=0)),1,0),
 (("floor",dict(drift=1)),2,0),(("door",dict(o=(.10,1),end=1)),3,0)]),
]
def cut(p):
    s=re.split(r'(?<=[.?!])\s+',p.strip()); out=[]
    for x in s:
        if out and (len(out[-1])<22 or len(x)<22 or (len(out[-1])+len(x)<112 and not(len(out[-1])>70 and len(x)>45))): out[-1]+=' '+x
        else: out.append(x)
    return out
CH=[]
for (cid,title,sc),tx in zip(PLAN,TX):
    a=0; S=[]
    for i,((k,p),n,w) in enumerate(sc):
        o=[w if w and i==0 else .6+w]
        for j,t in enumerate(tx[a:a+n]):
            q=[t.strip()] if t.strip()=='The Invisible Paths.' else cut(t); end=t.strip()=='The Invisible Paths.'
            if j: o.append(1.0 if not end else 2.0)
            for z,x in enumerate(q): o.append(x) if z==0 else o.extend([.65,x])
        last=i==len(sc)-1; o.append((7.0 if cid=='c09' else 5.5 if cid=='c01' else 2.6) if last else 1.5); S.append(('abcdefghijkl'[i],(k,p),o)); a+=n
    assert a==len(tx),(cid,a,len(tx)); CH.append((cid,title,S))
if __name__=='__main__': print(sum(len(x.split()) for c in CH for s in c[2] for x in s[2] if isinstance(x,str)),max(len(x) for c in CH for s in c[2] for x in s[2] if isinstance(x,str)))
