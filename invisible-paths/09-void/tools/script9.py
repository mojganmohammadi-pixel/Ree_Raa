# Episode 9. Words come from scripts/09.md; here every group of paragraphs gets its picture. (key,(picture,params),how many paragraphs,{paragraph: extra silence before it})
import re,os
MD=open(os.path.expanduser('~/rr/invisible-paths/scripts/09.md')).read().split('\n## Pictures')[0]
TX=[[x for x in ch.split('\n') if x.strip()][1:] for ch in MD.split('\n## ')[1:]]
PLAN=[
("c01","The bowl",[
 (("bowl",{}),3,2.8),(("wheel",{}),1,0),(("bowl",dict(glow=1,z=(1.0,1.05))),1,0),(("door",dict(o=(.5,.03))),1,.6),(("clouds",dict(k=(0,.06),title=1)),3,.8)]),
("c02","The shortest scroll",[
 (("page",dict(lines=3)),2,4.8),(("sign",dict(ch="空",out=1)),2,1),(("page",dict(lines=1)),1,0),(("cave",{}),1,0),(("page",dict(lines=0)),2,.8),(("mountain",dict(light=.55,pan=1,seed=91)),1,0),(("puddle",{}),1,0)]),
("c03","What it is not",[
 (("fog",{}),2,4.8),(("shadow",dict(n=3)),2,0),(("puddle",{}),2,0),(("clip",dict(k="rainB")),1,.8),(("lamps",{}),1,0),(("bench",dict(g=(1,.3))),1,0),(("clouds",dict(k=(.15,.32),s=40)),2,.8)]),
("c04","By knowing what exists",[
 (("path",dict(grow=.6)),3,4.8),(("edge",{}),2,0),(("strings",dict(mode="pluck")),3,.6),(("atwin",{}),3,.8)]),
("c05","The clouds",[
 (("clouds",dict(k=(.0,.05),dark=.5,s=80,seed=1)),1,4.8),(("polish",dict(k=(0,1))),1,0),(("clouds",dict(k=(.20,.85),s=20,seed=2)),4,.6),(("clouds",dict(k=(.02,.30),dark=.4,s=10,seed=3)),3,.8),(("whet",{}),2,.6)]),
("c06","The white of the paper",[
 (("branch",{}),4,4.8),(("cutcard",{}),1,0),(("white",{}),2,.8),(("signs",{}),1,0),(("page",dict(lines=0)),2,.8),(("bench",dict(g=(.6,.25))),2,.6)]),
("c07","No intention",[
 (("stroke",dict(rate=.4)),2,4.8),(("cup",dict(a=.8,b=1)),1,0),(("stairs",{}),2,0),(("door",dict(o=(.04,.3))),1,0),(("strings",dict(mode="pluck")),1,0),(("shadow",dict(n=1)),1,0),(("drift",{}),3,.6)]),
("c08","Nothing to say",[
 (("quiet",{}),2,4.8),(("quiet",dict(b=1)),1,9.5),(("clouds",dict(k=(.45,.6),dark=1,s=60,seed=4)),2,.8),(("light",dict(d=(1,.6))),2,.6),(("puddle",{}),2,.8)]),
("c09","The bowl again",[
 (("bowl",dict(eve=1)),1,4.8),(("bowl",dict(eve=1,fill=(0,1),t0=.6,z=(1.16,1.2))),2,0),(("quiet",dict(b=1)),2,.8),(("beams",{}),2,.6),(("stairs",{}),2,0),(("bowl",dict(eve=1,fill=(1,1),z=(1.3,1.55),cy=460,end=1)),3,.8)]),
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
