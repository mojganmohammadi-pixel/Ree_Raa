# Episode 10. Words come from scripts/10.md; here every group of paragraphs gets its picture. (key,(picture,params),how many paragraphs,{paragraph: extra silence before it})
import re,os
MD=open(os.path.expanduser('~/rr/invisible-paths/scripts/10.md')).read().split('\n## Pictures')[0]
TX=[[x for x in ch.split('\n') if x.strip()][1:] for ch in MD.split('\n## ')[1:]]
PLAN=[
("c01","The street",[
 (("hill",dict(who=(.02,.42))),1,2.8),(("shop",dict(bus="t")),1,0),(("mountain",dict(light=.6,pan=1,seed=101)),1,0),(("shop",dict(o=1.,q=((760,.62),(930,.66)))),1,0),(("cup",dict(a=.8,b=1)),1,0),(("lamps",{}),1,0),(("hill",dict(who=(.42,.75))),1,.4),(("clouds",dict(k=(.6,.85),title=1,s=30,seed=5)),3,.8)]),
("c02","A room with different things",[
 (("light",dict(d=(1,.8))),1,4.8),(("things",{}),2,0),(("branch",{}),1,0),(("page",dict(lines=4)),1,0),(("mountain",dict(light=.5,pan=-1,seed=103)),1,0),(("shelf",dict(m=2)),2,0),(("stroke",dict(rate=.4)),1,.6)]),
("c03","The moon in cold water",[
 (("page",dict(lines=4)),1,4.8),(("sign",dict(ch="戰氣",size=350,dy=80)),1,0),(("flame",dict(m="wild")),1,0),(("moon",{}),3,1.2),(("recap3",{}),1,0) if 0 else (("clouds",dict(k=(.5,.9),dark=.8,s=70,seed=6)),1,0),(("page",dict(lines=0)),2,0),(("moon",{}),2,.8)]),
("c04","The shadow",[
 (("ground",{}),3,4.8),(("shadow",dict(n=2)),1,.6),(("path",dict(grow=.9)),1,0),(("ground",dict(down=1)),1,.8),(("two10",dict(t=2.)),1,0),(("mountain",dict(light=.3,pan=1,seed=105)),1,0),(("cave",{}),1,0),(("tree",{}),1,.6)]),
("c05","The everyday body",[
 (("water",dict(env="window",swell="wake",drops=[1.5,6.0])),1,4.8),(("bowl",dict(eve=0,fill=(0,1),t0=.8)),2,0),(("cup",dict(a=.8,b=1)),1,0),(("two10",dict(t=.52)),4,.6),(("light",dict(d=(0,.3))),1,0),(("room",dict(w=(.6,.6))),1,0),(("branch",{}),1,.8)]),
("c06","Small things",[
 (("nine",dict(n=9)),1,4.8),(("quiet",dict(b=1)),1,0),(("glass",dict(f=(1,0),dry=0)),1,0) if 0 else (("cup",dict(a=.8,b=1)),1,0),(("yard",{}),3,.6),(("turncup",{}),1,.4),(("lamps",{}),1,0),(("path",dict(grow=.8)),2,.8)]),
("c07","What is left",[
 (("things",{}),1,4.8),(("copies",{}),3,.4),(("path",dict(grow=.4)),1,.6),(("room",dict(w=(.6,.6))),1,0),(("bench",dict(g=(.5,.15))),1,.8)]),
("c08","Ten doors",[
 (("ten",{}),6,4.8),(("door",dict(o=(.05,.35))),1,.6),(("gates",{}),1,0),(("path",dict(grow=.9)),1,0),(("hill",{}),1,.8)]),
("c09","The path",[
 (("shop",dict(o=1.,q=((700,.60),(860,.66),(1010,.58),(1180,.64)))),1,4.8),(("hill",dict(k=(0,.42))),3,0),(("boat",dict(k=(.6,1.))),1,0) if 0 else (("stroke",dict(rate=.4)),1,.6),(("mountain",dict(light=.6,pan=-1,seed=107)),2,.6),(("hill",dict(k=(.42,.62),end=1)),3,1.)]),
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
