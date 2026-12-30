import cv2,numpy as np,sys
q=[cv2.resize(cv2.imread(f'/tmp/w/cov/{n:02d}.jpg'),(800,450),interpolation=cv2.INTER_AREA) for n in range(1,11)]
B=np.full((5*466+16,2*816+16,3),12,np.uint8)
for i,im in enumerate(q): y,x=16+(i//2)*466,16+(i%2)*816; B[y:y+450,x:x+800]=im
cv2.imwrite('/tmp/w/cov/board.jpg',B,[1,92])
