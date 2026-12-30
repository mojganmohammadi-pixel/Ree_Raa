# Episode 5. Words come from scripts/05.md; here every group of paragraphs gets its picture. (key,(picture,params),how many paragraphs,{paragraph: extra silence before it})
import re,os
MD=open(os.path.expanduser('~/rr/invisible-paths/scripts/05.md')).read().split('\n## Pictures')[0]
TX=[[x for x in ch.split('\n') if x.strip()][1:] for ch in MD.split('\n## ')[1:]]
PLAN=[
("c01","Before the house",[
 (("field",dict(n=(0,2))),3,2.8),(("field",dict(n=(2,4),cord=1)),2,0),(("path",dict(grow=1)),1,0),(("page",dict(lines=5)),2,0),(("mountain",dict(light=.6,pan=1,seed=61,title=1)),3,.8)]),
("c02","Why earth",[
 (("mountain",dict(light=.5,pan=-1,seed=63)),1,4.8),(("layers",{}),5,0),(("house",dict(a=(0,.45))),1,0),(("aperture",dict(k="lakeA")),1,0),(("clip",dict(k="pondA")),2,0),(("fog",{}),1,0)]),
("c03","The carpenter",[
 (("whet",{}),2,4.8),(("page",dict(lines=0)),1,0),(("floor",dict(drift=1)),2,0),(("boards",{}),5,0),(("house",dict(a=(.35,1))),1,0),(("knot",dict(z=0)),1,0)]),
("c04","The knot",[
 (("knot",dict(z=1)),1,4.8),(("feed",dict(v=0)),1,0),(("marks",dict(n=60,run=1)),1,0),(("knot",dict(z=0)),2,0),(("beams",{}),1,0),(("clip",dict(k="rainB")),1,0),
 (("mountain",dict(light=.5,pan=1,seed=67)),2,0),(("bench",dict(g=(0,.8))),1,0),(("house",dict(a=(.8,1))),1,0)]),
("c05","One foot high",[
 (("model",dict(k=(0,.05))),2,4.8),(("model",dict(k=(.05,.15))),2,0),(("model",dict(k=(.15,1))),2,0),(("water",dict(env="window",swell="wake",drops=[1.5,6.0])),1,0),(("cup",dict(a=.8,b=1)),2,0),
 (("clip",dict(k="driveC")),1,0),(("floor",dict(drift=1)),1,0),(("path",dict(grow=.7)),2,0)]),
("c06","Every tool has its place",[
 (("mountain",dict(light=.45,pan=-1,seed=69)),1,4.8),(("shelf",dict(m=0)),1,0),(("shelf",dict(m=1)),2,0),(("clip",dict(k="rainD")),1,0),(("room",dict(w=(.7,.7))),1,0),(("shadow",dict(n=2)),2,0),(("shelf",dict(m=2)),1,0)]),
("c07","The rhythm in everything",[
 (("strings",dict(mode="pluck")),2,4.8),(("clip",dict(k="driveB")),1,0),(("still",{}),1,0),(("beams",{}),2,0),(("rings",{}),1,0),(("clip",dict(k="lakeA")),2,0),(("cup",dict(a=1,b=1)),1,0),(("house",dict(a=(1,.55))),1,0)]),
("c08","Nine stones",[
 (("rules",{}),10,4.8),(("mountain",dict(light=.5,pan=1,seed=17,walk=1)),1,0),(("stroke",dict(rate=.5)),1,0),(("aperture",dict(k="pondC")),1,0),(("page",dict(lines=3)),1,0),(("field",dict(n=(3,3))),1,0)]),
("c09","The first rain",[
 (("field",dict(n=(9,9),cord=2,eve=1)),2,4.8),(("floor",dict(drift=1)),1,0),(("clip",dict(k="pondA")),1,0),(("branch",{}),1,0),(("house",dict(a=(1,1))),1,0),
 (("stone",dict(r=0)),2,0),(("field",dict(n=(9,9),cord=2,eve=1,rain=1)),1,0),(("stone",dict(r=1,end=1)),4,.6)]),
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
