# Episode 7. Words come from scripts/07.md; here every group of paragraphs gets its picture. (key,(picture,params),how many paragraphs,{paragraph: extra silence before it})
import re,os
MD=open(os.path.expanduser('~/rr/invisible-paths/scripts/07.md')).read().split('\n## Pictures')[0]
TX=[[x for x in ch.split('\n') if x.strip()][1:] for ch in MD.split('\n## ')[1:]]
PLAN=[
("c01","The spark",[
 (("flame",dict(m="match")),4,2.8),(("shadow",dict(n=2)),1,0),(("water",dict(env="moon",swell="soft",drops=[1.5])),1,0),(("meet",dict(m=2)),1,0),(("flame",dict(m="low",title=1)),3,.8)]),
("c02","The scroll that burns",[
 (("mountain",dict(light=.3,pan=1,seed=71)),1,4.8),(("marks",dict(n=1000,fade=1)),1,0),(("strings",dict(mode="tension")),1,0),(("clip",dict(k="rainB")),1,0),(("page",dict(lines=4)),1,0),(("room",dict(w=(.2,.8))),1,0),(("fog",{}),1,0),(("flame",dict(m="steady")),2,0)]),
("c03","Where is the light",[
 (("path",dict(grow=.6)),1,4.8),(("place",dict(k=(0,0))),3,0),(("clip",dict(k="driveB")),2,0),(("place",dict(k=(0,.25))),2,0),(("place",dict(k=(.25,1))),1,0),(("bench",dict(g=(.8,0))),2,0)]),
("c04","Three ways to begin",[
 (("meet",dict(m=3)),3,4.8),(("meet",dict(m=0)),1,0),(("meet",dict(m=1)),1,0),(("meet",dict(m=2)),1,0),(("strings",dict(mode="pluck")),2,0),(("flame",dict(m="wild")),1,0),(("still",{}),2,0)]),
("c05","The pillow",[
 (("cloth",dict(m=0)),2,4.8),(("cloth",dict(m=1)),2,0),(("still",dict(stone=1)),1,0),(("cloth",dict(m=2)),3,0),(("gap",{}),1,0) if 0 else (("mountain",dict(light=.45,pan=-1,seed=73)),1,0),(("flame",dict(m="steady")),2,0),(("cloth",dict(m=3)),1,0)]),
("c06","To become the other",[
 (("slow",dict(k="pondA")),2,4.8),(("house7",dict(k=(0,.3))),1,0),(("door",dict(o=(0,0))),1,0),(("mountain",dict(light=.4,pan=1,seed=75)),2,0),(("door",dict(o=(0,.10))),2,0),(("shadow",dict(n=2)),2,0),(("house7",dict(k=(.3,1))),2,0)]),
("c07","Not a third time",[
 (("push",{}),3,4.8),(("push",dict(go=1)),1,0),(("stroke",dict(rate=.36)),1,0),(("mountain",dict(light=.6,pan=1,seed=77)),1,0),(("page",dict(lines=0)),1,0),(("weave",{}),5,0)]),
("c08","Crossing",[
 (("boat",dict(k=(0,.2))),2,4.8),(("boat",dict(k=(.2,.6),wind=1)),3,0),(("fog",{}),1,0),(("clip",dict(k="driveC")),1,0),(("cup",dict(a=.8,b=1)),1,0),(("nine",dict(n=7)),1,0),(("flame",dict(m="low")),2,0),(("boat",dict(k=(.6,1),dawn=1)),1,0)]),
("c09","Embers",[
 (("embers",dict(k=(0,.1))),2,4.8),(("embers",dict(k=(.1,1),blow=1)),1,0),(("mountain",dict(light=.22,pan=1,seed=79)),1,0),(("place",dict(k=(1,1))),3,0),(("clip",dict(k="lakeA")),1,0),(("embers",dict(k=(.2,.45),end=1)),3,.6)]),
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
