from lib import *
im=desert('dusk',300,y=850); glow(im,1420,840,300,(120,60,26),.8)
person(im,1440,1010,760,1.35,1,-1,hat='cap',shade=.6,tie=(190,160,80))
T(im,'Paris',90,330,CR,1,'cgi',400,'lm'); T(im,'Texas',250,690,CR,1,'cgi',400,'lm')
comma(im,905,470,120,RED)
T(im,'A FILM COURSE IN TEN LESSONS',104,960,CR,1,'Medium',34,'lm',8)
im=finish(im,3); Image.fromarray(im).resize((1280,720),Image.LANCZOS).save('/tmp/pt/cover.jpg',quality=93)
