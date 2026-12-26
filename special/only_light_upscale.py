import cv2,numpy as np,time
im=cv2.imread('win.png')[62:528]
im=cv2.fastNlMeansDenoisingColored(im,None,2,3,5,15)
f=im.astype(np.float32)/255; f=np.power(f,.62); g=(f*255).astype(np.uint8)   # lift the shadows before upscaling
s=cv2.dnn_superres.DnnSuperResImpl_create(); s.readModel('model/EDSR_x4.pb'); s.setModel('edsr',4)
t=time.time(); H=g.shape[0]; out=[]
for y in range(0,H,117):
    a=max(0,y-8);b=min(H,y+125); u=s.upsample(g[a:b]); out.append(u[(y-a)*4:(min(H,y+117)-a)*4])
o=np.vstack(out); cv2.imwrite('sr.png',o); print(o.shape,time.time()-t)
cv2.imwrite('sr_c.jpg',o[0:1864,1000:1700]); 
v=cv2.resize(o,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
for x in range(0,v.shape[1],100): cv2.putText(v,str(x//2),(x,12),0,.4,(255,255,255)); cv2.line(v,(x,0),(x,v.shape[0]),(70,70,70),1)
for y in range(0,v.shape[0],100): cv2.putText(v,str(y//2),(0,y+10),0,.4,(255,255,255)); cv2.line(v,(0,y),(v.shape[1],y),(70,70,70),1)
cv2.imwrite('sr_g.jpg',v)
