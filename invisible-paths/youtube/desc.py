import json,os,sys,importlib
W='/tmp/w/'; T=[l.strip() for l in open(W+'cov/titles.txt') if l.strip()[:2].isdigit()]
D={1:("Miyamoto Musashi says he fought more than sixty times and never lost. Then, at thirty, he looked back and said that he had not understood. This film begins there: how can I know myself, when the one who looks is also the one who is changing?","موساشی می‌گوید بیش از شصت بار جنگید و هرگز نباخت. در سی‌سالگی به پشت سر نگاه کرد، و گفت که نفهمیده است."),
2:("Someone draws the same line, again and again. From outside, nothing is happening. A film about discipline, practice, and the grey day when nothing comes.","چرا کاری را تکرار کنیم که از پیش بلدیم؟ فیلمی درباره نظم، تمرین، و روزی که هیچ چیز نمی‌آید."),
3:("What happens between the eye that looks and the person who sees? A Japanese swordsman and a French philosopher, who never met, sit at the same window.","میان چشمی که نگاه می‌کند، و کسی که می‌بیند، چه می‌گذرد؟"),
4:("Twenty-one short lines about walking alone, written near the end of a life. Can I stand alone, without closing the door to others?","آیا می‌توانم تنها بایستم، بی‌آنکه در را به روی دیگران ببندم؟"),
5:("Musashi opens his book not with a sword, but with a carpenter. What has to be under my feet, before I can move freely?","چه چیزی باید زیر پاهایم باشد، پیش از آنکه بتوانم آزاد حرکت کنم؟"),
6:("Water takes the shape of every vessel, and stays water. How can we change, without losing ourselves?","چگونه می‌توان تغییر کرد، بدون آنکه در هر تغییر، خود را گم کنیم؟"),
7:("Sometimes there is no way around. A film about conflict: in a kitchen, in a family, inside one person. And about what should still be standing when the fire has gone out.","وقتی حرکت به برخورد می‌رسد، چگونه عمل کنیم؟"),
8:("Musashi looks at the ways of other people, in order to understand his own. Can I learn from another way, without losing mine?","آیا می‌توانم از راهی دیگر بیاموزم، بی‌آنکه راه خودم را گم کنم؟"),
9:("The last scroll of the book is only a page or two. What is there, when nothing is there?","چه چیزی هست، وقتی هیچ چیز نیست؟"),
10:("After the void, we have to buy bread. The last film of the season asks what all of this has to do with an ordinary life.","اگر راه هرگز جای دیگری نبوده باشد چه؟")}
X={3:"Maurice Merleau-Ponty, Cézanne's Doubt, Eye and Mind and Phenomenology of Perception",4:"Dokkodo, The Way of Walking Alone, twenty-one lines attributed to Musashi",10:"Senki, a sheet of calligraphy attributed to Musashi, with a line by Bai Juyi"}
n=int(sys.argv[1]); os.chdir(W+f'ep{n}'); sys.path.insert(0,'.'); S=importlib.import_module(f'script{n}')
t=0; ch=[]
if n==6: ch.append((0,'Water')); t=162.75
for i,c in enumerate(S.CH): ch.append((t,c[1])); t+=sum(m['frames'] for m in json.load(open(c[0]+'.json')))/24
f=lambda s:f'{int(s)//60:02d}:{int(s)%60:02d}'
ti=T[n-1].split(None,1)[1] if T[n-1][:2].isdigit() else T[n-1]
o=ti+'\n\n'+D[n][0]+'\n\n'+D[n][1]+'\n\nThe Invisible Paths · راه‌های ناپیدا\nSeason one: Miyamoto Musashi · Film '+str(n)+' of 10\nEnglish narration, English and Persian subtitles · با زیرنویس فارسی\n\n'
o+='\n'.join(f'{f(a)} {b}' for a,b in ch)+'\n\nMain text: Miyamoto Musashi, The Book of Five Rings (English translation by Victor Harris)'+('. '+X[n] if n in X else '')+'.\nThe thoughts about our own life today are our interpretation, not his words.\n\nPictures: own photographs and videos, and drawn scenes. Voice made with a computer.\n\n#MiyamotoMusashi #BookOfFiveRings #Philosophy #موساشی\n'
open(W+f'yt/{n:02d}.txt','w').write(o); print(n,len(o),f(t),len(ti))
