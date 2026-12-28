# RIRA Instagram templates: python3 make.py  -> /tmp/gen/out
import base64,json,subprocess,os
W='/tmp/w/';b=lambda p:base64.b64encode(open(W+p,'rb').read()).decode()
F="".join(f"@font-face{{font-family:C;font-style:{s};font-weight:300 700;src:url(data:font/ttf;base64,{b('fonts/'+f)})}}" for s,f in(('normal','CormorantGaramond.ttf'),('italic','CormorantGaramond-Italic.ttf')))
CSS=F+"""*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;background:#0d0c0b;color:#e9e2d3;font-family:C;position:relative;overflow:hidden}
.g{position:absolute;inset:0;opacity:.09;background-image:url("data:image/svg+xml,%3Csvg viewBox='0 0 300 300' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='3'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='.5'/%3E%3C/svg%3E")}
.p{position:absolute;inset:78px 84px}.top,.bot{position:absolute;left:0;right:0;display:flex;justify-content:space-between;align-items:baseline;font-size:27px;letter-spacing:.11em;color:#a39b8d;font-weight:500}
.top{top:0;padding-bottom:22px;border-bottom:1px solid #e9e2d33a}.top b{font-size:46px;letter-spacing:.01em;color:#e9e2d3;font-weight:400;line-height:1}.bot{bottom:0}.a{color:#e0a85a}
.ph{position:absolute;left:0;right:0;top:112px;background-size:cover}.t{position:absolute;left:0;right:0;font-weight:400}h1{text-wrap:balance;font-weight:400;line-height:.98;letter-spacing:-.015em}em{font-style:italic}.s{text-wrap:balance;font-style:italic;color:#bdb5a6;line-height:1.25}"""
def page(lab,foot_l,foot_r,img=None,ih=0,pos='center',body='',top=None):
    ph=f"<div class='ph' style=\"height:{ih}px;background-image:url(data:image/jpeg;base64,{b('img/'+img)});background-position:{pos}\"></div>" if img else ''
    y=top if top is not None else 112+ih+48
    return f"<meta charset=utf-8><style>{CSS}</style><div class=p><div class=top><b>RIRA</b><span>{lab}</span></div>{ph}<div class=t style='top:{y}px'>{body}</div><div class=bot><span>{foot_l}</span><span class=a>{foot_r}</span></div></div><div class=g></div>"
h=lambda s,x:f"<h1 style='font-size:{s}px'>{x}</h1>"
sub=lambda x,s=42:f"<p class=s style='font-size:{s}px;margin-top:26px'>{x}</p>"
P={}
P['carousel-1']=page('CINEMA / 015','AKERMAN · WENDERS','SWIPE →','01.jpg',640,'center 60%',h(116,'The kitchen and <em>the road.</em>')+sub('Who gets to leave, and who stays?'))
P['carousel-2']=page('CINEMA / 015','THE KITCHEN AND THE ROAD','2 / 6',body=h(82,'A woman peels potatoes in a kitchen in Brussels.')+"<div style='height:70px'></div>"+h(82,'<em>A man walks through the Texas desert with an empty water jug.</em>')+"<p class=s style='font-size:46px;margin-top:80px;font-style:normal'>One does not leave the house.<br>The other has run away from his.<br>Both are silent.</p>",top=210)
P['carousel-3']=page('CINEMA / 015','JEANNE DIELMAN, 1975 · PARIS, TEXAS, 1984','3 / 6','04.jpg',500,'center',h(76,'Jeanne has a house with no place in it for herself.')+"<div style='height:34px'></div>"+h(76,'<em>Travis has a place with no house on it.</em>'))
P['carousel-4']=page('CINEMA / 015','THE KITCHEN AND THE ROAD','4 / 6','03.jpg',560,'center',h(88,'Cinema loves <em>the road.</em>')+sub('The one who leaves becomes the hero, and the one who stays becomes the background.',50))
P['carousel-5']=page('CINEMA / 015','THE KITCHEN AND THE ROAD','5 / 6','02.jpg',500,'center',h(74,'She works so as not to see time.<br><em>He walks to get ahead of it.</em>')+sub('Time finds them both.',50))
P['carousel-6']=page('CINEMA / 015','THINK BEYOND THE IMAGE.','6 / 6',body=h(118,'Are you the one who leaves, or <em>the one who stays?</em>')+"<p class=s style='font-size:46px;margin-top:70px;font-style:normal'>Send this to someone who stayed.</p><div style='border-top:1px solid #e9e2d33a;margin-top:90px;padding-top:40px;font-size:42px;line-height:1.4'>The full essay, in English and Persian:<br><span class=a>rirastudio.art</span></div>",top=240)
P['row-middle']=page('PHILOSOPHY / LESSON 04','A SCHOOL OF LOOKING','FREE →','02.jpg',560,'center',h(79,'How do we come close to another <em>without making them like us?</em>')+sub('On solitude.',44))
P['row-right']=page('PHOTOGRAPHY / SERIES 02','4 PHOTOGRAPHS','SWIPE →','03.jpg',640,'center',h(116,'A place kept for <em>someone.</em>')+sub('A chair, a platform, a street, a table.'))

L='PHILOSOPHY / LESSON 04';S='ON SOLITUDE'
P['solitude-1']=P.pop('row-middle').replace('FREE →','SWIPE →')
P['solitude-2']=page(L,S,'2 / 6','col.jpg',500,'70% center',h(76,'In solitude, I am <em>with myself.</em>')+sub('In loneliness, even this companion is missing.',50)+"<p style='font-size:34px;color:#a39b8d;margin-top:34px'>After Hannah Arendt</p>")
P['solitude-3']=page(L,S,'3 / 6','lane.jpg',500,'center 40%',h(72,'Sometimes we treat another person <em>as a thing.</em>')+sub('We measure them, use them, put them in a category.',50)+"<p style='font-size:34px;color:#a39b8d;margin-top:34px'>After Martin Buber, I and Thou, 1923</p>")
P['solitude-4']=page(L,S,'4 / 6','cor.jpg',560,'center',h(76,'Sometimes we turn to someone <em>wanting nothing.</em>')+sub('Then we, too, are changed.',50))
P['solitude-5']=page(L,'A SCHOOL OF LOOKING','5 / 6',body=f"<p style='font-size:36px;letter-spacing:.1em' class=a>EXERCISE</p><div style='height:36px'></div>"+h(96,'Spend one hour alone.')+sub('Without a phone, a book or music.',54)+"<div style='height:80px'></div>"+h(66,'Then write one page that begins and ends <em>with a question.</em>'),top=250)
P['solitude-6']=page(L,'THINK BEYOND THE IMAGE.','6 / 6',body=h(104,'When did you last see someone <em>without wanting anything from them?</em>')+"<p class=s style='font-size:46px;margin-top:64px;font-style:normal'>Save this for a quiet evening.</p><div style='border-top:1px solid #e9e2d33a;margin-top:80px;padding-top:40px;font-size:42px;line-height:1.4'>The full lesson is free:<br><span class=a>rirastudio.art</span></div>",top=210)
R='PHOTOGRAPHY / SERIES 02';T='A PLACE KEPT FOR SOMEONE'
P['place-1']=P.pop('row-right')
for i,(f,ih,line) in enumerate((('01.jpg',870,'A chair.'),('02.jpg',600,'A platform.'),('03.jpg',600,'A street.'),('04.jpg',600,'A table.')),2):
    P[f'place-{i}']=page(R,f'FIG. 0{i-1}',f'{i} / 6',f,ih,'center',h(84,f'<em>{line}</em>'))
P['place-6']=page(R,T,'6 / 6',body=h(100,'An empty place looks the same <em>before and after.</em>')+"<p class=s style='font-size:48px;margin-top:64px;font-style:normal'>We cannot tell whether someone has gone, or is still on the way.</p><div style='border-top:1px solid #e9e2d33a;margin-top:80px;padding-top:40px;font-size:42px;line-height:1.4'>Who do you keep a place for?<br><span class=a>rirastudio.art</span></div>",top=240)
# kitchen carousel without the two unconfirmed photos
P['kitchen-alt-1']=P['carousel-1'].replace(b('img/01.jpg'),b('img/cor.jpg'))
P['kitchen-alt-3']=P['carousel-3'].replace(b('img/04.jpg'),b('img/lane.jpg'))
P['profile']=f"<meta charset=utf-8><style>{CSS}body{{height:1080px}}</style><div style='position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:330px;letter-spacing:-.01em;padding-bottom:30px'>RIRA<span class=a>.</span></div><div class=g></div>"
os.makedirs('/tmp/gen/out',exist_ok=True);json.dump(P,open('/tmp/gen/p.json','w'))
open('/tmp/gen/r.js','w').write("""const {chromium}=require('playwright');const P=require('/tmp/gen/p.json');(async()=>{const b=await chromium.launch();await Promise.all(Object.entries(P).map(async([k,v])=>{const p=await b.newPage({viewport:{width:1080,height:k=='profile'?1080:1350}});await p.setContent(v);await p.evaluate(()=>document.fonts.ready);
const o=await p.evaluate(()=>{const t=document.querySelector('.t'),f=document.querySelector('.bot');return t?f.getBoundingClientRect().top-t.getBoundingClientRect().bottom:99});if(o<20)console.log('OVERLAP',k,o);
await p.screenshot({path:'/tmp/gen/out/'+k+'.jpg',type:'jpeg',quality:92})}));await b.close()})()""")
subprocess.run(['node','/tmp/gen/r.js'],check=True)
