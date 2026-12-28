import json,subprocess,sys
cfg=json.load(open(sys.argv[1])); V=cfg['src']; segs=cfg['segs']; END=cfg['END']; endsrc=cfg['endaudio']
# audio: concat segments with 0.15s fades, then end segment
parts=[]
for i,(s,d) in enumerate(segs+[endsrc]):
    o=f"/tmp/a{i}.wav"; subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s),'-t',str(d),'-i',V,'-vn','-ac','2','-ar','44100','-af',f'afade=t=in:d=0.15,afade=t=out:st={d-0.2}:d=0.2',o],check=True); parts.append(o)
lst='/tmp/alist.txt'; open(lst,'w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',lst,'-af','loudnorm=I=-16',cfg['out']],check=True)
