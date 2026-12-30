# Episode 8. Words come from scripts/08.md; here every group of paragraphs gets its picture. (key,(picture,params),how many paragraphs,{paragraph: extra silence before it})
import re,os
MD=open(os.path.expanduser('~/rr/invisible-paths/scripts/08.md')).read().split('\n## Pictures')[0]
TX=[[x for x in ch.split('\n') if x.strip()][1:] for ch in MD.split('\n## ')[1:]]
PLAN=[
("c01","The curtain",[
 (("curtain",{}),3,2.8),(("gust",{}),2,0),(("shadow",dict(n=3)),1,0),(("curtain",dict(big=1)),1,0),(("mountain",dict(light=.6,pan=1,seed=81,title=1)),3,.8)]),
("c02","Why he looks at the others",[
 (("curtain",{}),2,4.8),(("page",dict(lines=5)),1,0),(("mountain",dict(light=.45,pan=-1,seed=83)),2,0),(("door",dict(o=(.04,.16))),1,0),(("nine",dict(n=7)),1,0),(("place",dict(k=(1,1))),1,0),(("still",{}),2,0)]),
("c03","The longer sword",[
 (("long",dict(m=0)),2,4.8),(("long",dict(m=1)),2,0),(("room",dict(w=(.6,.6))),1,0),(("shelf",dict(m=2)),1,0),(("bench",dict(g=(1,.4))),1,0),(("long",dict(m=2)),1,0),(("lean",dict(m=0)),1,0),(("strings",dict(mode="pluck")),1,0),(("meet",dict(m=1)),2,0)]),
("c04","Too many forms",[
 (("signs",{}),2,4.8),(("stroke",dict(rate=.4)),1,0),(("mountain",dict(light=.5,pan=1,seed=85)),1,0),(("page",dict(lines=0)),1,0),(("feed",dict(v=1)),1,0),(("curtain",{}),1,0),(("house",dict(a=(.6,1))),1,0),(("branch",{}),2,0)]),
("c05","Where do you look",[
 (("aperture",dict(k="lakeA")),1,4.8),(("spot8",{}),2,0),(("ball",{}),1,0),(("juggle",{}),2,0),(("cup",dict(a=1,b=1)),1,0),(("clip",dict(k="driveC")),1,0),(("wide8",{}),1,0) if 0 else (("fog",{}),1,0),(("place",dict(k=(.6,1))),1,0)]),
("c06","Speed",[
 (("race",{}),4,4.8),(("strings",dict(mode="pluck")),1,0),(("drum",{}),2,0),(("clip",dict(k="driveB")),1,0),(("pendulum",{}),2,0),(("curtain",dict(calm=1)),1,0)]),
("c07","The mountain with two gates",[
 (("door",dict(o=(0,0))),2,4.8),(("shadow",dict(n=2)),1,0),(("nine",dict(n=9)),2,0),(("gates",{}),4,0),(("path",dict(grow=.8)),1,0),(("page",dict(lines=2)),1,0)]),
("c08","An open house",[
 (("mountain",dict(light=.55,pan=-1,seed=87)),2,4.8),(("door",dict(o=(.10,.02))),1,0),(("clip",dict(k="lakeA")),1,0),(("treewind",dict(g=.6)),1,0),(("treewind",dict(g=1)),2,0),(("clip",dict(k="pondC")),1,0),(("page",dict(lines=4)),1,0),(("bench",dict(g=(.5,.1))),1,0)]),
("c09","The window",[
 (("sheet8",{}),4,4.8),(("curtain",dict(eve=1,big=1)),2,0),(("still",{}),1,0),(("curtain",dict(eve=1,calm=1,end=1)),3,.6)]),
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
