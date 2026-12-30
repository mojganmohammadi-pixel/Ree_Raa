# Episode 3. Words come from scripts/03.md; here every group of paragraphs gets its picture. (key,(picture,params),how many paragraphs,{paragraph: extra silence before it})
import re,os
MD=open(os.path.expanduser('~/rr/invisible-paths/scripts/03.md')).read().split('\n## Pictures')[0]
TX=[[x for x in ch.split('\n') if x.strip()][1:] for ch in MD.split('\n## ')[1:]]
PLAN=[
("c01","The window",[
 (("glass",dict(f=(0,0))),2,2.8),(("glass",dict(f=(0,1),on="disappeared")),3,0),(("clip",dict(k="driveB")),2,0),(("floor",dict(drift=1)),2,0),
 (("mountain",dict(light=.55,pan=1,seed=33)),1,0),(("glass",dict(f=(1,0),title=1)),2,.8)]),
("c02","Two kinds of seeing",[
 (("page",dict(lines=4)),1,4.8),(("clip",dict(k="pondD")),1,0),(("two",{}),1,0),(("water",dict(env="window",swell="wake",drops=[1.0,5.0])),1,0),
 (("mountain",dict(light=.55,pan=-1,seed=37)),2,0),(("still",{}),2,0),(("blade",{}),3,0)]),
("c03","Far things near, near things far",[
 (("mountain",dict(light=.6,pan=1,seed=41,walk=1)),2,4.8),(("shadow",dict(n=2)),1,0),(("cup",dict(a=0,b=.12)),2,0),(("cup",dict(a=.12,b=1)),1,0),
 (("path",dict(grow=.4)),2,0),(("frame",dict(k="0167")),1,0),(("aperture",dict(k="lakeA")),1,0),(("clip",dict(k="rainB")),2,0)]),
("c04","A painter who could not finish",[
 (("patch",dict(t="mt",c=(0,.95))),2,4.8),(("tally",{}),2,0),(("patch",dict(t="ap",c=(.1,.55))),2,0),(("cup",dict(a=1,b=1)),1,0),
 (("patch",dict(t="ap",c=(.55,1.))),1,0),(("clip",dict(k="pondA")),1,0),(("patch",dict(t="mt",c=(.95,.25))),1,0),(("mountain",dict(walk=1,light=.5,pan=-1,seed=17)),1,0)]),
("c05","The body that sees",[
 (("dark",dict(o=0)),2,4.8),(("dark",dict(o=1)),1,0),(("shadow",dict(n=1)),2,0),(("stairs",{}),2,0),(("cane",{}),2,0),(("whet",{}),2,0),(("two",{}),2,0)]),
("c06","The one who is seen",[
 (("shadow",dict(n=1,water=1)),2,4.8),(("clip",dict(k="driveC")),1,0),(("patch",dict(t="mt",c=(.3,1.))),2,0),(("clip",dict(k="lakeA")),1,0),(("branch",{}),1,0),
 (("bench",dict(g=(0,.5))),2,0),(("path",dict(grow=1)),2,0)]),
("c07","What makes us blind",[
 (("clip",dict(k="rainD")),2,4.8),(("feed",dict(v=0)),1,0),(("snail",{}),1,0),(("aperture",dict(k="pondD")),1,0),(("feed",dict(v=1)),2,0),
 (("nine",dict(hi=6)),1,0),(("bench",dict(g=(.3,1))),1,0),(("floor",dict(drift=1)),1,0)]),
("c08","An exercise",[(("wide",{}),8,5.2),(("fog",{}),1,0),(("water",dict(env="moon",drops=[2.0])),2,0)]),
("c09","The window again",[
 (("glass",dict(f=(0,0),dry=1)),1,4.8),(("glass",dict(f=(0,0),dry=1,zoom=1)),2,0),(("clip",dict(k="pondA")),2,0),(("mountain",dict(light=.45,pan=1,seed=2,walk=1)),1,0),
 (("glass",dict(f=(0,1),dry=1,end=1)),3,0)]),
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
