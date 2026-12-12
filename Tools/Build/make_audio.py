# Synthesises every SFX_PH_* placeholder WAV into SourceArt/Audio. Pure standard library.
import math, random, wave, array, os, sys
R=22050; OUT=sys.argv[1]; random.seed(7); TAU=2*math.pi
def lp(x,fc):
    a=1-math.exp(-TAU*fc/R); y=0; o=[]
    for s in x: y+=a*(s-y); o.append(y)
    return o
def hp(x,fc): l=lp(x,fc); return [a-b for a,b in zip(x,l)]
def noise(t): return [random.uniform(-1,1) for _ in range(int(t*R))]
def env(x,a,r):
    n=len(x); A=max(1,int(a*R)); D=max(1,int(r*R))
    return [s*min(1,i/A)*min(1,(n-i)/D) for i,s in enumerate(x)]
def decay(x,k): return [s*math.exp(-k*i/R) for i,s in enumerate(x)]
def mix(*xs):
    n=max(map(len,xs)); return [sum(x[i] for x in xs if i<len(x)) for i in range(n)]
def gain(x,g): return [s*g for s in x]
def at(x,t,total): o=[0.0]*int(total*R); k=int(t*R); [o.__setitem__(k+i,s) for i,s in enumerate(x) if k+i<len(o)]; return o
def tone(f,t,shape='sin'):
    ph=0; o=[]
    for i in range(int(t*R)):
        fr=f(i/R) if callable(f) else f; ph+=fr/R
        o.append(math.sin(TAU*ph) if shape=='sin' else 2*(ph%1)-1); 
    return o
def loop(x,xf=.25):
    k=int(xf*R); h=x[:-k]; t=x[-k:]
    return [t[i]*(1-i/k)+h[i]*(i/k) if i<k else h[i] for i in range(len(h))]
def voice(base,t,wob,rough,bright,breaths):
    """Groaning throat: saw through moving formants, amplitude-gated by breaths per loop."""
    s=tone(lambda q:base*(1+wob*math.sin(TAU*q*.7)+.04*math.sin(TAU*q*5.3)),t,'saw')
    s=[a*(1-rough+rough*abs(math.sin(TAU*i/R*23+3*math.sin(i/R*9)))) for i,a in enumerate(s)]
    b=mix(lp(lp(s,bright),bright),gain(lp(noise(t),bright*1.6),.35))
    return [a*max(0,math.sin(math.pi*((i/R)*breaths/t%1)))**.8 for i,a in enumerate(b)]
def bell(f,t,k): return decay(mix(tone(f,t),gain(tone(f*2.01,t),.5),gain(tone(f*2.99,t),.3)),k)
def thud(f,t=.25,n=.4): return decay(mix(tone(lambda q:f*(1-.5*q/t),t),gain(lp(noise(t),900),n)),22)
def step(fc,body): return mix(gain(decay(lp(noise(.14),fc),38),1.0),gain(thud(body,.14,.1),.6))
def wind(t,fc,depth): 
    n=lp(lp(noise(t),fc),fc); return [s*(1-depth+depth*(.5+.5*math.sin(TAU*i/R*2/t))*(.7+.3*math.sin(TAU*i/R*5/t))) for i,s in enumerate(n)]
def drip(f): return decay(tone(lambda q:f*(1+1.5*q),.12),40)
def creak(t): return env([a*(.4+.6*abs(math.sin(i/R*TAU*(9+14*i/R)))) for i,a in enumerate(lp(tone(lambda q:170+60*math.sin(q*3),t,'saw'),900))],.2,.3)
S={}
S['Zombie_Unaware']=(loop(voice(62,6.25,.10,.35,420,2)),.45)
S['Zombie_Suspicious']=(loop(voice(96,4.25,.28,.65,800,5)),.6)
S['Zombie_Hunting']=(loop(voice(128,2.25,.20,.85,1500,5)),.85)
S['Zombie_Attack']=(env(voice(150,.8,.4,.9,2200,1),.02,.2),.95)
S['Zombie_Stunned']=(env(voice(80,1.4,.5,.5,600,3),.02,.5),.7)
for i,(fc,b) in enumerate(((1900,95),(1500,85),(2300,105))): S['Step_Stone%d'%(i+1)]=(step(fc,b),.5)
for i in (1,2): S['Step_Wood%d'%i]=(mix(step(900,150+20*i),gain(decay(tone(230+i*18,.12),45),.5)),.55)
for i in (1,2): S['Step_Dirt%d'%i]=(step(600+i*90,60),.4)
S['Land']=(mix(thud(70,.35,.8),step(1500,80)),.8)
S['Shove']=(mix(env(hp(lp(noise(.3),1800),250),.05,.2),at(thud(90,.2),.1,.35)),.8)
S['Pot_Break']=(mix(decay(hp(noise(.6),1800),11),*[at(gain(bell(random.uniform(1800,5200),.2,30),.5),random.uniform(0,.35),.7) for _ in range(12)]),.95)
S['Throw']=(env(lp(noise(.25),1400),.08,.15),.35)
S['Pickup']=(mix(bell(660,.4,9),at(bell(990,.5,8),.09,.6)),.45)
S['Door_Open']=(mix(creak(1.3),at(thud(60,.3),1.1,1.5)),.7)
S['Door_Locked']=(mix(thud(140,.2),at(thud(120,.2),.16,.5),gain(at(decay(hp(noise(.1),3000),30),.16,.5),.5)),.7)
S['Hide']=(mix(gain(creak(.6),.5),env(lp(noise(.5),1200),.1,.3)),.45)
S['Hurt']=(mix(env(voice(170,.4,.3,.4,1500,1),.01,.2),thud(80,.2)),.8)
S['Breath_Heavy']=(loop([a*max(0,math.sin(TAU*i/R*.8))**1.2 for i,a in enumerate(hp(lp(noise(2.75),1500),350))]),.45)
S['Death_Sting']=(env(mix(gain(tone(lambda q:110*(1-.12*q),3,'saw'),.3),gain(tone(lambda q:116.5*(1-.12*q),3,'saw'),.3),decay(bell(55,3,1.2),.5),thud(45,.5)),.01,1.4),.9)
S['Sting_Spotted']=(env(mix(gain(tone(440,1.1,'saw'),.25),gain(tone(466,1.1,'saw'),.25),gain(tone(622,1.1,'saw'),.2),gain(hp(noise(1.1),3000),.08)),.005,.8),.6)
S['Sting_TaskDone']=(mix(*[at(bell(f,1.4,3),i*.16,2.2) for i,f in enumerate((392,494,587,784))]),.5)
S['Torch_Loop']=(loop(mix(gain(lp(noise(4.25),500),.8),*[at(gain(decay(hp(noise(.02),2500),260),random.uniform(.4,1)),random.uniform(0,4.2),4.25) for _ in range(46)])),.35)
S['Torch_Snuff']=(env(decay(hp(noise(.9),2200),5),.01,.4),.45)
S['Torch_Light']=(env(mix(lp(noise(.7),1500),gain(thud(70,.4),.5)),.08,.45),.55)
S['Amb_Courtyard']=(loop(wind(10.5,420,.8),.5),.55)
S['Amb_Kitchen']=(loop(mix(gain(wind(8.5,180,.4),1),*[at(gain(creak(.7),.05),t,8.5) for t in (2.1,6.0)]),.5),.35)
S['Amb_Chapel']=(loop(mix(wind(10.5,260,.5),*[gain(tone(f,10.5),.012) for f in (110,165,220.5)]),.5),.4)
S['Amb_Cellar']=(loop(mix(gain(wind(9.5,140,.3),1),*[at(gain(drip(random.uniform(700,1500)),.16),random.uniform(.2,9),9.5) for _ in range(9)]),.5),.45)
S['Amb_Throne']=(loop(mix(*[gain([s*(.7+.3*math.sin(TAU*i/R/12)) for i,s in enumerate(tone(f,12.5))],g) for f,g in ((98,.3),(147,.22),(196,.16),(247,.10),(294,.07))],gain(lp(noise(12.5),300),.2)),.5),.35)
S['Distant_Groan']=(env(lp(voice(70,3.2,.2,.3,300,1),350),.6,1.4),.4)
S['Creak']=(creak(1.6),.35)
S['Drip']=(drip(1000),.4)
S['Scroll_Open']=(env([a*(.4+.6*random.random()) for a in hp(lp(noise(.5),5000),900)],.1,.2),.35)
S['UI_Click']=(decay(tone(900,.06),70),.3)
for i,(b,t) in enumerate(((120,1.5),(105,2.0),(135,1.1))): S['King_Mumble%d'%(i+1)]=(env([s*(.25+.75*abs(math.sin(i2/R*TAU*2.6+math.sin(i2/R*7)))) for i2,s in enumerate(lp(tone(lambda q:b*(1+.14*math.sin(q*8)+.06*math.sin(q*19)),t,'saw'),900))],.04,.2),.65)
S['Goose_Honk']=(mix(env(lp(hp(tone(lambda q:420-90*q,.28,'saw'),300),2400),.01,.08),at(env(lp(hp(tone(lambda q:390-80*q,.3,'saw'),300),2300),.01,.1),.36,.75)),.8)
for n,(x,g) in S.items():
    m=sum(x)/len(x); x=[s-m for s in x]; p=max(abs(s) for s in x) or 1
    with wave.open(os.path.join(OUT,'SFX_PH_%s.wav'%n),'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes(array.array('h',[int(32000*g*s/p) for s in x]).tobytes())
print(len(S),'files')
