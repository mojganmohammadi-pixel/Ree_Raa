import numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('/tmp/k/kokoro-v1.0.onnx','/tmp/k/voices-v1.0.bin')
for v,l in(('af_heart','en-us'),('bf_emma','en-gb'),('bm_george','en-gb')):
    out=[np.zeros(9600)]
    for s in["Look at this photo. Nothing is happening in it.","And still, it holds you. Why?","The empty part is not missing something. It is the subject."]:
        out+=[k.create(s,voice=v,speed=.88,lang=l)[0],np.zeros(9600)]
    sf.write(f'v_{v}.wav',np.concatenate(out),24000)
