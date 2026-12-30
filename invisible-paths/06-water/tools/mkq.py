import sys,json
n=sys.argv[1]; o=[]
for i in range(1,10):
    c=f'c0{i}'; F=sum(m['frames'] for m in json.load(open(f'/tmp/w/ep{n}/{c}.json'))); k=max(1,round(F/425))
    for j in range(k): o.append(f'python3 film{n}.py part {c} {F*j//k} {F*(j+1)//k} parts/{c}_{j:02d}.mp4')
open(f'/tmp/w/ep{n}/queue.txt','w').write('\n'.join(o)+'\n'); print(len(o))
