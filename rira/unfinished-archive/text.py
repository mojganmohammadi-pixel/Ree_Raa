import base64,json,subprocess
F=lambda f:base64.b64encode(open('/tmp/w/fonts/'+f,'rb').read()).decode()
css=f"@font-face{{font-family:C;font-weight:300 700;src:url(data:font/ttf;base64,{F('CormorantGaramond.ttf')})}}@font-face{{font-family:C;font-style:italic;font-weight:300 700;src:url(data:font/ttf;base64,{F('CormorantGaramond-Italic.ttf')})}}"+"*{margin:0}body{width:1080px;height:1920px;font-family:C;color:#2a2520;font-weight:500}div{position:absolute;white-space:nowrap}.r{left:110px;right:110px;display:flex;justify-content:space-between;align-items:baseline;font-size:27px;letter-spacing:.1em;font-weight:600;color:#6b5f50}b{font-size:42px;letter-spacing:0;font-weight:500;color:#2a2520}.c{left:110px;font-size:64px;line-height:1.1}i{font-style:italic}"
E={'head':'<div class=r style="top:300px"><b>Silence <i>in Frames</i></b><span>THE UNFINISHED ARCHIVE / 001</span></div>',
'never':'<div style="left:150px;top:474px;font-size:48px;font-style:italic;color:#5c5145">A photograph never taken.</div>',
'l1':'<div class=c style="top:1276px">A street after rain.</div>'}
for k,y,t in(('l2',1350,'The sky has fallen to the ground'),('l3',1422,'and lies there, upside down'),('l4',1494,'and perfectly still.')):E[k]=f'<div class=c style="top:{y}px"><i>{t}</i></div>'
E['foot']='<div class=r style="top:1600px"><span>WHAT WOULD YOU PUT IN THE EMPTY PART?</span></div>'
json.dump({k:f'<style>{css}</style>{v}' for k,v in E.items()},open('h.json','w'))
subprocess.run(['node','-e',"const{chromium}=require('playwright'),h=require('/tmp/arc/h.json');(async()=>{const b=await chromium.launch();for(const k in h){const p=await b.newPage({viewport:{width:1080,height:1920}});await p.setContent(h[k]);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:'/tmp/arc/'+k+'.png',omitBackground:true})}await b.close()})()"],check=True)
from PIL import Image
json.dump({k:Image.open(k+'.png').convert('RGBA').getchannel('A').getbbox() for k in E},open('t.json','w'))
