# Episode 2. Words come from scripts/02.md; here every group of paragraphs gets its picture. (key,(picture,params),how many paragraphs,{paragraph: extra silence before it})
import re,os
MD=open(os.path.expanduser('~/rr/invisible-paths/scripts/02.md')).read().split('\n## Pictures')[0]
TX=[[x for x in ch.split('\n') if x.strip()][1:] for ch in MD.split('\n## ')[1:]]
PLAN=[
("c01","Discipline and Practice",[
 (("stroke",dict(rate=.16)),3,2.6),(("stroke",dict(rate=.5,start=2)),4,0),
 (("mountain",dict(light=.6,pan=1,seed=15)),2,0),(("cave",dict(night=1)),1,0),(("path",dict(grow=1,title=1)),2,.8)]),
("c02","A road with no short cut",[
 (("path",dict(grow=.8)),2,4.6),(("page",dict(lines=5)),2,0),(("mountain",dict(light=.5,pan=-1,seed=17,walk=1)),3,0),
 (("clip",dict(k="driveC")),1,0),(("clip",dict(k="rainB")),2,0),(("two",{}),1,0)]),
("c03","A thousand days, ten thousand days",[
 (("marks",dict(n=1000,run=1)),2,4.6),(("forge",dict(cold=1)),1,0),(("marks",dict(n=10000,run=1)),4,0),
 (("forge",{}),2,0),(("whet",{}),1,0),(("clip",dict(k="pondA")),2,0),(("still",{}),2,0)]),
("c04","Everything is heavy at first",[
 (("lift",dict(a=0,b=.05)),2,4.6),(("strings",dict(mode="pluck")),1,0),(("floor",dict(drift=1)),2,0),
 (("steps",dict(alt=1)),3,0),(("lift",dict(a=.05,b=1)),2,0),(("ink",dict(k="dance")),1,0)]),
("c05","Yesterday's self",[
 (("shadow",dict(n=2)),2,4.6),(("clip",dict(k="driveB")),2,0),(("shadow",dict(n=1,water=1)),3,0),
 (("frame",dict(k="0178")),2,0),(("clip",dict(k="rainD")),2,0)]),
("c06","The tool on the table",[
 (("page",dict(lines=0)),1,4.6),(("whet",{}),2,0),(("floor",dict(drift=1)),2,0),(("aperture",dict(k="lakeA")),3,0),
 (("whet",dict(close=1)),2,0),(("water",dict(env="lantern",drops=[2.0,9.0])),2,0)]),
("c07","When practice becomes a wall",[
 (("wall",{}),3,4.6),(("nine",dict(hi=1)),2,0),(("water",dict(env="window",swell="wake",drops=[1.0,6.0])),2,0),
 (("branch",{}),1,0),(("stroke",dict(rate=1.2,start=6)),1,0),(("fog",{}),2,0)]),
("c08","The day when nothing comes",[
 (("fog",dict(pan=1)),3,5.2),(("still",{}),2,0),(("mountain",dict(light=.45,pan=.5,seed=19)),2,0),
 (("point",dict(late=1)),1,0),(("path",dict(grow=.3)),2,0),(("strings",dict(mode="pluck")),2,0)]),
("c09","The last sheet",[
 (("sheets",dict(phase=0)),2,4.6),(("sheets",dict(phase=1)),2,0),(("path",dict(grow=1,full=1)),2,.8),
 (("clip",dict(k="rainC")),1,0),(("mountain",dict(walk=1,light=.5,end=1,seed=2)),3,0)]),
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
