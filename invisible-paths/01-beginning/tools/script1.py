# Episode 1. (key,(picture,params),[pause | paragraph ...]); paragraphs are cut into sentences for the captions
import re
RAW=[
("c01","The Beginning of the Way",[
("a",("mountain",dict(walk=1)),[3.0,"It is early. The light has not yet decided to be day.","An old man is climbing a mountain.",.5,"He walks slowly. He knows this kind of path: stone, root, wet leaves. He has walked most of his life."]),
("b",("cave",{}),["Near the top there is a cave. He goes in. He bows. He sits down.","In front of him there is paper, a brush, and ink."]),
("c",("page",{}),["For almost fifty years, this man has held a sword. Now he holds something much lighter. And perhaps much more difficult.",.4,"Because a sword asks: who is in front of you?",.6,"And an empty page asks: who are you?"]),
("d",("mountain",dict(light=.5,pan=1,seed=3)),["His name is Miyamoto Musashi. It is the year 1643, in the south of Japan. He says he is sixty years old. In less than two years he will be dead.","He is about to write a book on strategy. But before he explains anything, before the first rule, the first position, the first strike, he does something simple.",.4,"He looks back."]),
("e",("path",dict(grow=.25)),["He asks how he became the person who is sitting there.","We often think that a path begins with the first step. But maybe it begins later. Maybe it begins on the day we turn around, and see that we have been walking."]),
("f",("water",dict(env="moon",drops=[2.0])),["In this season, we will follow one man, and one small book. Not to become warriors. We will not learn how to win.","We will ask what a person can learn by staying with one thing for a whole life."]),
("g",("clip",dict(k="driveB")),["There are paths we can see. A road. A profession. A name on a door."]),
("h",("mountain",dict(light=.9,pan=-1,seed=9,title=1)),["And there are paths that nobody sees, not even the one who walks them.",1.0,"Welcome to The Invisible Paths.",5.5]),
]),
("c02","The man and the legend",[
("a",("shadow",dict(n=1)),[4.6,"Before we go further, we should be careful.","Musashi is one of those people who have almost disappeared behind their own story."]),
("b",("shadow",dict(n=5)),["There are novels about him. There are films. There are prints in which he fights giant creatures. There is the famous duel on an island, where he is said to arrive late, with a wooden sword cut from an oar.","Much of this was written long after he died. Some of it may be true. Some of it is only beautiful."]),
("c",("fog",{}),["Even simple facts are uncertain. We do not know exactly when he was born. It was probably around 1584. We are not sure where. He himself says that he is a warrior from Harima. Other traditions give another place.",.4,"So who is the real Musashi?"]),
("d",("water",dict(env="window",swell="wake",drops=[1.5,8.0])),["This is not only a problem for historians. It is a small mirror.","Think of your own life. There is the person your mother describes. There is the person your friends know. There is the one in the photographs. There is the one in your documents, with a date and a number."]),
("e",("clip",dict(k="rainC")),["And there is the story that you tell yourself, at night, when you cannot sleep.",.6,"Which one of them is you?"]),
("f",("shadow",dict(n=5,back=1)),["We usually believe that others have a false picture of us, and that we have the true one. But our own story was also written afterwards. We also remove some scenes. We also make some battles bigger.","To know yourself does not mean to find the one correct legend.",.5,"Perhaps it begins when you notice that you have one."]),
]),
("c03","The boy who won",[
("a",("page",dict(lines=5)),[4.6,"In the opening of his book, Musashi tells his life in a few lines. It is very short. He does not decorate it.","He says that he turned his heart to strategy when he was young."]),
("b",("marks",dict(n=60,step=[1,2,3])),["He says that at thirteen he fought for the first time, against a swordsman called Arima Kihei, and won.","At sixteen he won again. At twenty-one he went to the capital, and met fighters who were known everywhere. He won."]),
("c",("marks",dict(n=60,run=1)),["He says that he went from province to province, and fought more than sixty times, and never lost. And all this, he says, was between the age of thirteen and the age of twenty-eight or twenty-nine.","We have only his word for much of this. He was writing as an old man, about a boy who had been gone for a long time."]),
("d",("floor",dict(drift=1)),["But let us stay with the picture.","A child of thirteen, standing in front of a grown man. A real death is possible, on both sides. We should not make this beautiful. Someone did not go home.",.8]),
("e",("marks",dict(n=60,run=2)),["And then, victory. Then another. Then sixty.",.4,"What does a person learn about himself, when he always wins?"]),
("f",("steps",dict(alt=1)),["It seems that he should learn everything. He has been tested more than anyone. The world has answered him sixty times, and each time it said yes.",.5,"But success has a strange quality. It closes the question."]),
("g",("aperture",dict(k="lakeB")),["When something goes wrong, we ask why. We lie awake. We look at every detail. When something goes well, we say: of course. That is who I am.","A student who always has good marks may not know if she loves the subject, or only the marks."]),
("h",("frame",dict(k="0178")),["A photographer whose pictures are admired may begin to repeat the admired picture.","A person who is always strong may not know what is under the strength.",.5,"Failure hurts, but it opens a door. Success is warm, and it can lock one."]),
("i",("water",dict(env="lantern",drops=[])),["This is our reading, not Musashi's sentence. But something like this seems to happen to him. Because the most important moment in his short story is not one of the sixty fights.",.4,"It is a moment when nothing happens."]),
]),
("c04","Thirty",[
("a",("still",{}),[4.8,"He passes the age of thirty. And he looks back.","He looks at all those victories. And he comes to a conclusion that few winners ever reach.",.5,"He says that he did not win because he had truly understood strategy."]),
("b",("marks",dict(n=60,fade=1)),["Perhaps, he says, it was a natural gift. Perhaps it was the order of heaven. Perhaps the others were simply not good enough.",.8,"Listen to how quiet this is."]),
("c",("mountain",dict(light=.35,pan=1,seed=5)),["Nobody had defeated him. No one had told him that he was wrong. He could have lived for the rest of his life as the man of sixty victories. The world had already agreed.",.4,"And he took it apart himself."]),
("d",("gap",{}),["He separated two things that we almost always mix together: the result, and the understanding.","It worked. That is one thing.",.3,"I know why it worked. That is another.",.4,"Between these two there is a gap. Most of the time we do not see it, because the result is standing in front of it."]),
("e",("clip",dict(k="rainD")),["Have you ever done something well, and secretly known that it was luck?","Have you ever been praised for something, and felt a little cold, because you did not know if you could do it again?",.5,"That cold feeling is not weakness. It may be the beginning of honesty."]),
("f",("ink",dict(k="hold")),["To know yourself does not always mean discovering something hidden and wonderful inside. Sometimes it means giving something back. Saying: this was not mine. This was a gift. This was chance. This was other people.",.4,"And then looking at what is left."]),
("g",("still",dict(stone=1)),[.6,"It may be very small.",.5,"But it is a place where you can stand.",2.0]),
]),
("c05","Twenty years",[
("a",("stroke",dict(rate=.5)),[4.8,"What does he do after that?","Here the text becomes almost silent. He says that he went on, morning and evening, searching for a deeper principle.","And that he came to the way of strategy when he was about fifty."]),
("b",("stroke",dict(rate=2.2,start=12)),["Read that again. At thirty he understood that he did not understand. And then it took twenty years.",.4,"One sentence in a book. Seven thousand mornings in a life."]),
("c",("marks",dict(n=7300,run=1)),["We do not like this part of the story. A film would skip it. We would see a man with a sword, a little music, a few seasons passing, and then the same man with grey hair, and wise eyes.",.4,"But the invisible path is exactly there, in the part that is cut."]),
("d",("strings",dict(mode="pluck")),["Think of a pianist who can already play the piece, and begins again with one hand.","Think of someone who learns a new language at forty, and becomes a child again in every sentence."]),
("e",("floor",dict(drift=1)),["Think of someone after a separation, or a loss, who is learning a thing that has no name: how to be this new person, in the same kitchen.",.6,"From outside, nothing is happening.","Nobody congratulates you for the morning when you did not give up."]),
("f",("clip",dict(k="driveC")),["We live in a time that asks us to know ourselves quickly. Answer ten questions, and see your type. Find your passion. Write yourself in one line under your photograph.","Musashi's answer is slower. It is almost impolite.",.7,"Twenty years."]),
("g",("path",dict(grow=1)),["Not because he was slow. Perhaps because the self is not an object that is waiting to be found, like a key under a stone.","Perhaps it is more like a path across a field. It was not there before. It appears because someone keeps walking.",2.2]),
]),
("c06","No teacher",[
("a",("mountain",dict(light=.75,pan=-1,seed=8)),[4.6,"After fifty, Musashi says something surprising.","He says that since then he has passed his days without searching for any special way. And that, with what strategy taught him, he practises many arts and skills. In all of them, he says, he has no teacher.",.4,"This is a proud sentence. We can hear the old fighter in it. But we should not read it too quickly."]),
("b",("branch",{}),["We know that he painted. Some ink paintings that carry his name have survived. In one of them, a small bird sits on a long, thin, dead branch. A shrike. The branch is one line. Almost the whole picture is empty.","Look at that line. It cannot be corrected. Ink does not allow it. The hand either knows, or it does not."]),
("c",("ink",dict(k="dance")),["To have no teacher does not have to mean: I owe nothing to anyone. Everyone who holds a brush has received the brush from somebody.","It may mean that there is a moment when nobody else can take the next step for you."]),
("d",("aperture",dict(k="pondC")),["A teacher can show you how to hold the camera. She cannot see for you.","A friend can listen for a whole night. He cannot decide for you in the morning.",.4,"And a book, even this one, can only bring you to the door."]),
("e",("page",dict(lines=0)),["In the same opening, Musashi says that he will not borrow the old words of Buddhism or of Confucius, or old stories of war, to explain what he means. He wants to say it in his own words.","This, too, is a way of knowing yourself."]),
("f",("still",{}),["Try it once. Take something that you believe deeply. And try to say it without any sentence that you have heard before.",.8,"There may be a long silence.",3.0,"Stay in it for a moment. It is an honest silence. It shows us where our own voice has not yet begun.",1.6]),
]),
("c07","What cannot be seen",[
("a",("nine",{}),[4.6,"In the first scroll of the book, Musashi gives nine short rules to those who want to learn his way.","Most of them are plain. Do not have crooked thoughts. Train. Touch every art. Pay attention, even to small things.",.4,"The seventh is different.",.3,"It says: perceive what the eye cannot see.",1.0]),
("b",("fog",dict(pan=1)),["Our series takes its name from the neighbourhood of this sentence.","In a fight, it is probably a practical rule. The intention of the other person is not visible. Neither is a change in rhythm, before it becomes a movement. Whoever sees only what has already appeared will always be late."]),
("c",("water",dict(env="moon",swell="wake",drops=[1.0,9.0])),["But let us turn the rule around for a moment, and point it at ourselves. This is our step, not his.",.4,"What is it in me that I do not see?","There is a simple reason why this is hard. The eye sees the whole room, but not itself.","I can see your habit in one evening. I may live with my own for thirty years, and call it my character."]),
("d",("clip",dict(k="pondD")),["So we need detours. We need mirrors that are not made of glass.","The work we do is a mirror. It shows how we behave when it becomes boring."]),
("e",("photo",dict(k="0177",refl=1,move=.05)),["Other people are mirrors. Not when they praise us. When they irritate us.","Tiredness is a mirror. So is waiting. So is the way we close a door when we think that we are alone."]),
("f",("shadow",dict(n=1,water=1)),["For Musashi, strategy was such a mirror. He looked into it every day, for a whole life, and it did not flatter him.","Each of us may need one thing like that. It does not have to be great. It may be a garden, a language, a camera, a child, a loaf of bread.",.4,"One thing that we stay with for long enough, so that it begins to tell us the truth.",1.6]),
]),
("c08","The one who looks is changing",[
("a",("path",dict(grow=1,full=1)),[4.8,"Now we can return to our question.",.3,"How can I know myself, when the one who looks is also the one who is changing?"]),
("b",("shadow",dict(n=3)),["The boy of thirteen could not know the man of thirty. The man of thirty looked back at the boy, and saw something the boy had never seen. The man of sixty, in the cave, looked back at both.",.5,"Which of them was the real one?"]),
("c",("still",dict(stone=1)),["Perhaps we ask the wrong way. We ask as if there were a statue inside us, and time were only the dust on it.","But if you wait until you are finished to know yourself, you will never begin. And if you decide too early who you are, you will spend your life defending a photograph."]),
("d",("path",dict(grow=.6,lamp=1)),["Maybe there is a third way. To know yourself as you know a path. Not all of it. You know where your foot is. You know a little of what is behind you. You see a few metres ahead, if the light is good.",.6,"And this is enough to walk."]),
("e",("nine",dict(n=21)),["A few days before he died, Musashi is said to have given his book to a student, together with a page of twenty-one short lines. It is called Dokkodo, the way of walking alone.","One of those lines says, in simple words: about what I have done, I do not regret."]),
("f",("mountain",dict(light=.6,pan=1,seed=11)),["We can hear it as hardness. A man who does not look back.","But we know that he did look back. The whole beginning of his book is a man looking back.","So perhaps it means something else. To look at everything that you were: the child, the winner, the one who did not understand. And not to send any of them away.",2.0]),
]),
("c09","The first line",[
("a",("cave",dict(night=1)),[4.6,"The cave again. It is still dark outside.","Musashi writes that he took up his brush in the night, at the hour of the tiger. For us, that is before dawn, about four in the morning."]),
("b",("point",{}),["The page is empty.",.6,"He has a whole life behind him, and he is a beginner.",.6,"The brush comes down. It touches the paper. For a moment there is only a black point.",.8,"Not yet a word. Not yet a way.",.4,"But it is a beginning."]),
("c",("stroke",dict(rate=.35)),["In the next episode, the point becomes a line. And the line has to be drawn again tomorrow, and the day after. We will speak about discipline, and about the quiet, stubborn beauty of practice."]),
("d",("mountain",dict(walk=1,light=.45,end=1)),["Until then, one small question to take with you.",.6,"What have you been walking towards, all this time, without giving it a name?",2.5,"The Invisible Paths.",7.0]),
]),
]
def cut(p):
    s=re.split(r'(?<=[.?!])\s+',p); out=[]
    for x in s:
        if out and len(out[-1])+len(x)<112 and not(len(out[-1])>70 and len(x)>45): out[-1]+=' '+x
        else: out.append(x)
    return out
def flat(items,last):
    o=[]; first=True
    for it in items:
        if isinstance(it,(int,float)): o.append(it); continue
        if first and not o: o.append(.6)
        elif not isinstance(o[-1],(int,float)): o.append(.95)
        else: o[-1]=o[-1]+.55 if not first else o[-1]
        first=False
        q=cut(it)
        for i,x in enumerate(q): o.append(x) if i==0 else o.extend([.62,x])
    if not isinstance(items[-1],(int,float)): o.append(2.6 if last else 1.5)
    return o
CH=[(c,t,[(k,v,flat(it,i==len(s)-1)) for i,(k,v,it) in enumerate(s)]) for c,t,s in RAW]
if __name__=='__main__': print(sum(len(x.split()) for c in CH for s in c[2] for x in s[2] if isinstance(x,str)),max(len(x) for c in CH for s in c[2] for x in s[2] if isinstance(x,str)))
