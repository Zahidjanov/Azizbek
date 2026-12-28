import json,subprocess,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=json.load(open('tl.json'));C=D['C'];T=D['T'];N=int((T+.1)*SR);rng=np.random.default_rng(7)
A=lambda i:C[i]['a'];B=lambda i:C[i]['b'];W=lambda i,k:C[i]['a']+C[i]['ws'][k][1];E_=lambda i,k:C[i]['a']+C[i]['ws'][k][2]
def bus(): return np.zeros((N,2),np.float32)
music,sfx,vox=bus(),bus(),bus()
def add(b,t,x,g=1.,pan=0.):
    x=np.asarray(x,np.float32)
    if x.ndim==1: x=np.stack([x*min(1,1-pan),x*min(1,1+pan)],1)
    i=int(t*SR);j0=max(0,-i);i=max(0,i);n=min(len(x)-j0,N-i)
    if n>0:b[i:i+n]+=x[j0:j0+n]*g
tt=lambda d:np.arange(int(d*SR))/SR
def filt(x,lo=None,hi=None,o=2):
    if lo and hi: s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo: s=butter(o,lo,'high',fs=SR,output='sos')
    else: s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x,axis=0)
ns=lambda d:rng.standard_normal(int(d*SR))
def ir(d,hp=200,lp=5000,seed=1):
    r=np.random.default_rng(seed);t=tt(d);x=r.standard_normal((len(t),2))*np.exp(-t*6.9/d)[:,None];x=filt(filt(x,lo=hp),hi=lp);return x/np.sqrt((x**2).sum(0)).max()
def verb(x,d,wet,**k):
    if x.ndim==1:x=np.stack([x,x],1)
    I=ir(d,**k);y=np.stack([fftconvolve(x[:,c],I[:,c]) for c in(0,1)],1)*wet;y[:len(x)]+=x;return y
fade=lambda x,a=.005,b=.02:x*np.minimum(1,np.minimum(np.arange(len(x))/(a*SR+1),(len(x)-np.arange(len(x)))/(b*SR+1))) if x.ndim==1 else x*fade(np.ones(len(x)),a,b)[:,None]
# ---------- sfx library
def boom(d=1.6,f=62,g=1):t=tt(d);return np.tanh(2.2*np.sin(2*np.pi*(f*t+38*(1-np.exp(-t*22))/22*2))*np.exp(-t*3.4/d*1.4))*g+filt(ns(d),hi=900)*np.exp(-t*20)*.6
def hit(d=2.2):t=tt(d);x=boom(d,48);x+=sum(np.sin(2*np.pi*f*t+k)*np.exp(-t*(1.6+k*.5)) for k,f in enumerate([311,329.6,466,493,1244]))*.16;x+=filt(ns(d),lo=2500)*np.exp(-t*9)*.4;return verb(x*.8,2.4,.5)
def scare(d=1.7):
    t=tt(d);x=sum(np.sign(np.sin(2*np.pi*f*(1+.012*np.sin(2*np.pi*(6+k)*t))*t))*.12 for k,f in enumerate([587,622,880,932,1318,1396]));x=filt(x,hi=5200)+filt(ns(d),700,5000)*.35;return verb(np.tanh(x*1.8)*np.exp(-t*2.1)+boom(d,45)*.9,1.8,.35)
def riser(d,g=1):t=tt(d);u=t/d;x=filt(ns(d),lo=400)*u**3*.45+np.sin(2*np.pi*(90*t+260*t**2/d/2))*u**2*.35+np.sin(2*np.pi*(95*t+280*t**2/d/2))*u**2*.3;return fade(x*g,.05,.01)
def whoosh(d=.5,a=400,b=4000):t=tt(d);u=t/d;x=ns(d);y=filt(x,a,b);return y*np.sin(np.pi*u)**2*.7
def heart(g=1):return np.concatenate([boom(.22,50)*.9,np.zeros(int(.04*SR)),boom(.4,44)*.7])*g
def tick(f=2600):t=tt(.05);return (np.sin(2*np.pi*f*t)*.5+ns(.05)*.4)*np.exp(-t*130)
def knock():t=tt(.35);return verb((np.sin(2*np.pi*(95+50*np.exp(-t*50))*t)*np.exp(-t*22)+filt(ns(.35),300,1500)*np.exp(-t*60)*1.2),.9,.35,lp=2500)
def step(g=1,m=0):t=tt(.18);return verb((np.sin(2*np.pi*80*t)*np.exp(-t*40)+filt(ns(.18),700,3500)*np.exp(-t*70)*.5)*g,.7,.3)
def clunk():t=tt(.6);return verb(boom(.5,70)*.8+sum(np.sin(2*np.pi*f*t)[:int(.5*SR)] for f in(410,733,1190))*np.exp(-tt(.5)*16)*.22,1.6,.5) if 0 else verb(boom(.5,70)*.8+sum(np.sin(2*np.pi*f*tt(.5)) for f in(410,733,1190))*np.exp(-tt(.5)*16)*.22,1.6,.5)
def door(d=1.2):t=tt(d);x=filt(ns(d),120,900)*(.5+.5*np.sin(2*np.pi*31*t))*.5+np.sin(2*np.pi*(150+60*t)*t)*.07;return verb(fade(x,.05,.2),1.3,.4)
def static(d,g=.1):x=filt(ns(d),900,5200);return fade(x*g*(.6+.4*(rng.random(len(x)//400+1)>.3).repeat(400)[:len(x)]),.01,.03)
def alarm(d):t=tt(d);s=np.sin(2*np.pi*np.cumsum(520+180*(np.sin(2*np.pi*1.1*t)>0))/SR);return verb(filt(np.tanh(s*2),300,2400)*.25,2.2,.6,lp=2500)
def growl(d=1.5,g=1):
    t=tt(d);e=np.sin(np.pi*np.minimum(1,t/d))**.6;f=58+26*np.sin(np.pi*t/d);p=2*np.pi*np.cumsum(f)/SR;x=sum(np.sin(p*k+k)/k**.7 for k in range(1,16))*(.5+.5*np.sin(2*np.pi*27*t)**2)+filt(ns(d),150,1400)*1.6*(.4+.6*np.sin(2*np.pi*31*t)**2);return verb(np.tanh(x*.7)*e*g,1.8,.4,lp=3500)
def sob(d):
    t=tt(d);f=520+90*np.sin(2*np.pi*.8*t)+16*np.sin(2*np.pi*7*t);p=2*np.pi*np.cumsum(f)/SR;x=(np.sin(p)+.4*np.sin(2*p)+.2*np.sin(3*p))*np.maximum(0,np.sin(2*np.pi*1.05*t))**1.5*.12+filt(ns(d),900,3000)*np.maximum(0,-np.sin(2*np.pi*1.05*t))**3*.05;return verb(x,2.5,.9)
def bell(f,d=1.3,g=1):t=tt(d);return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*q) for r,a,q in((1,1,3),(2,.5,5),(3.01,.28,8),(5.4,.12,14)))*g*.3
def box_(f,d=1.8):t=tt(d);return (np.sin(2*np.pi*f*t)*np.exp(-t*3)+.4*np.sin(2*np.pi*f*4.02*t)*np.exp(-t*11)+.15*np.sin(2*np.pi*f*7.1*t)*np.exp(-t*20))*.3
def pop():t=tt(.25);return verb(filt(ns(.25),500,6000)*np.exp(-t*50)+np.sin(2*np.pi*(300+500*t)*t)*np.exp(-t*30)*.5,.6,.3)
def ding():return verb(bell(1318,1.2)+bell(1976,1.2)*.6,1.2,.3)
def squish():t=tt(.35);f=180+260*np.sin(np.pi*t/.35);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/.35)*.4+filt(ns(.35),300,1800)*np.sin(np.pi*t/.35)**2*.15
def fw():t=tt(1.3);x=np.zeros((len(t),2));x+=filt(ns(1.3),120,2500)[:,None]*np.exp(-t*5)[:,None]*.6;cr=(rng.random(len(t))>.9985)*rng.standard_normal(len(t))*4;x+=filt(cr,lo=1800)[:,None]*np.exp(-((t-.45)/.35)**2)[:,None]*1.2;return verb(x,1.6,.4)
# ---------- music
def drone(d,f=55,g=.2,mv=.1):
    t=tt(d);x=np.zeros((len(t),2))
    for k,(m,a) in enumerate(((1,1),(1.004,.8),(1.5,.35),(2.01,.3),(2.997,.12),(1.0595*2,.10))):
        for c in(0,1): x[:,c]+=a*np.sin(2*np.pi*f*m*t*(1+.0008*c)+k+c+.6*np.sin(2*np.pi*mv*(k+1)*t))*(.7+.3*np.sin(2*np.pi*mv*t*(1+k*.3)+k))
    x+=filt(rng.standard_normal((len(t),2)),90,420)*.35;return fade(x*g,.6,.6)

mid=lambda m:440*2**((m-69)/12)
def pad(ch,d,g=.05):
    t=tt(d);x=sum(np.sin(2*np.pi*mid(m)*t*(1+.002*c)+c)+.35*np.sin(4*np.pi*mid(m)*t) for m in ch for c in(0,1));return verb(filt(x,hi=2400)*np.minimum(1,np.minimum(t/.7,(d-t)/.9))*g,2.4,.6)
def pno(m,d=2.4,g=.3):
    t=tt(d);f=mid(m);x=sum(np.sin(2*np.pi*f*k*(1+.0004*k*k)*t)*np.exp(-t*(1.6+k*.9))/k**1.4 for k in range(1,8));x[:int(.003*SR)]*=np.linspace(0,1,int(.003*SR));return verb(x*g,2.0,.35)
# hook + canteen + horror beds
add(music,0,drone(A(2)+.2,46.2,.25,.25))
bt=60/112                                             # small cosy tune in the canteen, broken by the radio
for i,m in enumerate([72,76,79,81,79,76,74,71]):add(music,A(2)+i*bt,pno(m,1.6),.32,.2)
for i,c in enumerate([(48,55,60,64),(45,52,57,60)]):add(music,A(2)+i*4*bt*.98,pad(c,4*bt+.8),.6)
add(music,A(3)+.2,drone(A(8)-A(3),49,.2,.15));add(music,A(8),drone(A(15)-A(8)+.3,46.2,.24,.2))
# run pulse
def pulse(a,b,bpm,g=1,root=55):
    st=60/bpm/2;k=0
    while a+k*st<b-.05:
        q=a+k*st
        if k%4==0:add(music,q,boom(.35,54),.42*g)
        tb=tt(.18);n=root*[1,1,1.189,1,1.335,1.189,1,.891][k%8];add(music,q,filt(np.sign(np.sin(2*np.pi*n*tb)),hi=900)*np.exp(-tb*12),.17*g)
        if k%8==4:add(music,q,filt(ns(.2),900,6500)*np.exp(-tt(.2)*22),.22*g)
        add(music,q,filt(ns(.05),lo=7000)*np.exp(-tt(.05)*90),.09*g);k+=1
pulse(A(8),W(8,2)-.05,150,.8)
# squad anthem (original): drums, bass, brass-like stabs
sq0=A(15)-.05;sq1=A(17)-.02;st=60/140/2;k=0
br=lambda m,d=.32:filt(sum(np.sign(np.sin(2*np.pi*mid(m)*(1+q)*tt(d))) for q in(-.003,.003)),200,3000)*np.exp(-tt(d)*5)*.3
rf=[57,None,57,60,None,57,64,62,60,None,60,64,None,62,60,55]
while sq0+k*st<sq1:
    q=sq0+k*st
    if k%4==0 or k%8==3:add(music,q,boom(.32,56),.55)
    if k%4==2:add(music,q,verb(filt(ns(.2),1000,7000)*np.exp(-tt(.2)*20),.6,.2),.36)
    add(music,q,filt(ns(.05),lo=7000)*np.exp(-tt(.05)*80),.13)
    m=rf[k%16]
    if m:add(music,q,verb(br(m),.6,.15),.42,-.15);add(music,q,verb(br(m+7),.6,.15),.22,.25)
    tb=tt(.2);add(music,q,filt(np.sign(np.sin(2*np.pi*mid((33,33,36,31)[(k//4)%4])*tb)),hi=600)*np.exp(-tb*9),.26);k+=1
add(music,sq0-.02,hit(),.5)
for i,m in enumerate([72,76,79,84,79,76,72,79,84,88,84,79]):add(music,A(17)+.05+i*.23,bell(mid(m),.6),.42,.2)   # 999: toy melody
# vault
add(music,A(18)-.1,drone(A(22)-A(18)-.3,41.2,.27,.2));add(music,A(18),pad((57,60,64,71),4.6),.7)
def murmur(d):
    x=np.zeros((int(d*SR),2))
    import glob
    fs=[f'w/{i}.wav' for i in (2,3,7,8,11,15,18,24,28,6,13)]
    for n in range(int(d*5)):
        _,y=wavfile.read(fs[rng.integers(len(fs))]);k=2**(rng.integers(-5,6)/12);y=np.interp(np.arange(0,len(y),k),np.arange(len(y)),y);L_=int(rng.uniform(.4,1.1)*SR);o=rng.integers(0,max(1,len(y)-L_));y=y[o:o+L_][::(-1 if rng.random()<.5 else 1)];y=y*np.hanning(len(y));p=rng.uniform(-.9,.9);a=rng.integers(0,max(1,len(x)-len(y)));m_=min(len(y),len(x)-a);x[a:a+m_]+=np.stack([y*(1-p)/2,y*(1+p)/2],1)[:m_]
    return fade(verb(filt(x,300,3200),2.5,.7),.5,.25)
add(sfx,A(18)-.05,murmur(A(20)-A(18)),.85);add(sfx,A(20),murmur(A(22)-.45-A(20)),.45)
# silence, then lonely piano; builds to release
for i,(q,m) in enumerate([(0,69),(.55,72),(1.1,76),(1.65,74),(2.5,72),(3.1,69),(3.7,67),(4.4,69)]):add(music,A(23)+.2+q,pno(m),.55,.15*(-1)**i)
add(music,A(23)+.1,pad((45,57,60,64),4.6),.5)
P=[(A(25)-.05,(53,60,65,69)),(A(25)+1.55,(55,59,62,67)),(A(26)-.05,(48,60,64,67,72)),(A(27)-.05,(53,60,65,69,72)),(A(28)-.05,(48,55,64,67,76)),(A(28)+1.7,(57,60,64,69)),(A(29)-.35,(53,60,65,72)),(A(29)+.9,(48,55,64,72))]
for n,(q,c) in enumerate(P):
    e=P[n+1][0] if n<len(P)-1 else A(30)+.6
    add(music,q,pad(c,e-q+1.2,.06),.95)
    for i in range(int((e-q)/.22)):add(music,q+i*.22,pno([c[1],c[2],c[3],c[2]+12,c[3],c[-1]+12][i%6],1.4,.2),.5 if n>1 else .32,.3*(-1)**i)
    if 2<=n<=4:add(music,q,boom(1.2,46),.4)
add(music,A(30)+.3,drone(A(31)-A(30)+.6,55,.12));add(music,A(31)+.8,drone(T-A(31)-.9,43.6,.27,.15))
# weeping mask motif
for i,m in enumerate([76,75,72,71,69]):add(music,A(33)-.3+i*.42,verb(box_(mid(m)*(1+.005*np.sin(i*2.1))),2.4,.7),.36,.2*np.sin(i))
# ---------- sfx cues
S=lambda t,x,g=1.,p=0.:add(sfx,t,x,g,p)
S(0,hit(),.6)
for i in range(4):S(i*.38+.01,ding(),.42,(i-1.5)*.2);S(A(1)+.1+i*.24,whoosh(.5,500,5000),.55,(i-1.5)*.2);S(A(1)+.62+i*.24,squish(),.5)
S(W(0,5)+.15,hit(1.5),.45)
S(A(2)-.15,whoosh(.4),.5);S(A(2),boom(1,52),.6)
for q in np.arange(A(2)+.5,A(3),.75):S(q,tick(3400),.10,.3)
S(W(2,2),pop(),.45);S(W(3,1)-.05,static(.45),1.5);S(A(4)-.1,static(.2),1.3);S(A(4),static(B(4)-A(4),.05),1);S(A(4),hit(1.6),.45)
S(W(5,3)-.03,whoosh(.4),.6)
t_=tt(1.5);S(W(5,3),np.sin(2*np.pi*3100*t_)*np.exp(-t_*1.2)*.12,.8);S(W(5,3)+.05,boom(1.2,40),.7);S(B(5)+.15,heart(),.7)
S(A(7)+.3,heart(),.55);S(A(7)+1.2,heart(),.55);S(W(7,4)-.02,hit(1.6),.45)
for i in range(6):S(W(7,4)+i*.4,tick(2300),.35)
q=A(8)
while q<W(8,2)-.05:S(q,step(),.7);q+=np.pi/15
S(W(8,2)-.05,door(.8),.7);S(W(8,5)-.05,riser(B(8)-W(8,5)+.2),.5);S(A(9)-.1,scare(1.5),.5)
S(A(10)-.05,whoosh(.6),.7)
for i in range(7):S(A(10)+.15+i*.2,clunk(),.42,(i%2-.5)*.4)
q=A(10)
while q<B(10)+.2:S(q,step(max(.2,1-(q-A(10))*.5)),.7);q+=np.pi/16
S(W(11,7)-.06,hit(),.6);S(W(11,7),growl(1.2,.5),.45);S(W(11,7)+.3,squish(),.4)
S(A(12)-.05,filt(ns(.35),1500,8000)*np.hanning(int(.35*SR))*.5,.8);S(W(12,1),pop(),.4)
S(A(13)-.15,whoosh(.8,120,900),.6);S(A(14)-.05,growl(1.7,.7),.55);S(W(14,3),boom(.8,50),.8)
q=A(15)
while q<A(16)-.05:S(q,step(),.6);S(q+.03,boom(.25,60),.3);q+=np.pi/6.5
S(A(16),whoosh(.4),.6);S(A(16)+.38,boom(.8,48),1);S(A(16)+.4,filt(ns(.7),800,3500)*np.exp(-tt(.7)*6)*.5,.5)
Z=W(16,3)-.05;S(Z+.05,knock(),.9);S(Z+.25,knock(),1);S(Z+.45,boom(1.6,42),1.2);S(Z+.45,verb(sum(np.sin(2*np.pi*f*tt(1))*np.exp(-tt(1)*(5+k)) for k,f in enumerate((233,391,587,1120,1874)))*.22+ns(1.)*np.exp(-tt(1)*9)*.4,1.8,.5),1.0)
for i in range(6):S(A(17)+.1+i*np.pi/6.5,squish(),.6)
S(A(18)-.2,whoosh(1.2,100,900),.8);S(A(18),boom(2,36),.7);S(A(19)-.1,hit(),.6);S(W(19,3),riser(B(19)-W(19,3)),.4)
S(A(20)+.2,filt(ns(.9),2500,7000)*(.5+.5*np.sin(2*np.pi*7*tt(.9)))*np.hanning(int(.9*SR))*.25,1);S(A(21)-.05,filt(ns(.3),1500,8000)*np.hanning(int(.3*SR))*.5,.8);S(A(21),hit(1.4),.4)
S(A(22)-.45,boom(1.6,38),.9);S(A(22)+1.0,heart(),.35)
S(A(24),verb(boom(.4,70)*.5,1.5,.6),.5);S(W(25,4),ding(),.35)
S(A(26)-.1,riser(1.6),.55);S(A(26)+.1,murmur(1.9),.8);S(W(26,2),whoosh(1.4,300,6000),1)
for i in range(14):S(A(26)+.3+i*.12,bell(mid([72,76,79,84][i%4]+12*(i//7)),.7),.28,(i%5-2)*.2)
S(A(27)-.08,hit(1.6),.3);S(W(27,1),pop(),.8);S(W(27,1)+.05,ding(),.6)
w_=tt(A(30)-A(28));S(A(28)-.05,fade(filt(rng.standard_normal((len(w_),2)),200,900)*(.5+.5*np.sin(2*np.pi*.3*w_))[:,None],.5,.5),.12)
S(A(30)-.1,door(1.0),.7);S(W(30,3)-.1,clunk(),.8)
S(A(31)-.2,static(.2),1.2);S(A(31),static(B(31)-A(31),.045),1);S(W(31,4)-.05,hit(1.8),.55)
S(A(32)-.1,clunk(),.7);S(A(32)+.1,heart(),.7);S(A(32)+1.0,heart(),.8);S(A(32)+.7,riser(A(33)-A(32)-.85),.8);S(A(32)+.5,sob(1.6),.9)
S(A(33)-.13,scare(1.8),.75);S(A(33)+.8,sob(1.5),.6)
S(TE:=B(33)+.3,hit(2),.8);S(TE+.6,pop(),.5)
# ---------- voices
def ff(i,af):
    b=subprocess.run(['ffmpeg','-v','error','-i',f'w/{i}.wav','-af',af,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout;return np.frombuffer(b,np.float32).copy()
def ps(i,st,form=1):
    k=2**(st/12);return ff(i,f'asetrate={SR*k:.0f},aresample={SR},atempo={1/k:.5f}')
def mixv(*xs):
    n=max(len(x) for x in xs);y=np.zeros(n)
    for x in xs:y[:len(x)]+=x
    return y
comp='acompressor=threshold=-22dB:ratio=3:attack=6:release=90:makeup=1.6'
for c in C:
    i,s=c['i'],c['s'];g=1
    if s=='N':
        x=ff(i,'highpass=f=80,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1.2:g=2.5,'+comp);inn=i in(2,15,16,17,25,26,28);x=verb(x,.5,.06 if inn else .10)
        if i<2 or i in(21,22,24):x=verb(ff(i,'highpass=f=80,equalizer=f=200:t=q:w=1:g=3,'+comp),1.6,.22)
    elif s=='A':x=verb(np.tanh(ff(i,comp)*1.9),1.1,.3);g=1.05
    elif s=='X':
        a=ff(i,comp);x=np.tanh(filt(mixv(a,ps(i,-3)*.5),380,3100,3)*4.2)*.33;x=verb(x,.4,.08)
    elif s=='Q':x=verb(ff(i,'highpass=f=90,'+comp),.6,.08)
    elif s=='F':a=ps(i,-1.2);x=verb(mixv(a,ps(i,-5)*.35,np.concatenate([np.zeros(int(.03*SR)),ps(i,3)*.18])),2.8,.4);g=1.1
    elif s=='m':a=ff(i,comp+',volume=0.8');x=verb(mixv(a*.9,ps(i,-2)*.3),2.2,.25)
    elif s=='P':x=np.tanh(filt(ff(i,comp),380,3100,3)*4.2)*.33;x=verb(x,.3,.05)
    elif s=='O':a=ff(i,comp);x=verb(filt(mixv(a,ps(i,-.4)*.4),hi=2100),2.0,.45,lp=2500);g=1.25
    elif s=='C':a=ff(i,comp);tq=np.arange(len(a))/SR;b=ps(i,-3.5);x=mixv(a*(.8+.2*np.sin(2*np.pi*33*tq)),b*.6,np.concatenate([np.zeros(int(.018*SR)),ps(i,.5)*.45]));x=verb(np.tanh(x*1.3)*.75,1.5,.28)
    elif s=='M':a=ff(i,comp);x=mixv(a*.75,ps(i,-3)*.7,np.concatenate([np.zeros(int(.022*SR)),ps(i,.25)*.35]));x=verb(x*.75,2.0 if i<18 else .9,.3 if i<18 else .13)
    elif s=='D':a=ps(i,-1.6);x=verb(mixv(a,filt(ps(i,-6),hi=900)*.4)*.9,1.6,.22 if i<18 else .1)
    elif s=='R':a=ps(i,-5.5);tq=np.arange(len(a))/SR;x=np.tanh(mixv(a*(.65+.35*np.sin(2*np.pi*38*tq)),ps(i,-9)*.8)*2.2)*.62;x=verb(x,1,.2);g=1.05
    elif s=='L':x=np.zeros((int(1.3*SR),2))
    else:a=ff(i,'highpass=f=70,equalizer=f=170:t=q:w=1:g=3,'+comp);x=verb(a,1.4,.14);g=1.15
    if s=='L':
        for k,(st,dl,p) in enumerate(((0,0,0),(-4,.02,-.5),(3,.035,.5),(-7,.01,.2),(5,.05,-.3),(1.5,.06,.4))):add(vox,c['a']+dl,verb(ps(i,st),1,.2),.52,0) if p==0 else add(vox,c['a']+dl,ps(i,st),.4,p)
    else: add(vox,c['a'],x,g)
# ---------- mix with ducking
e=np.abs(vox).max(1);h=480;m=e[:len(e)//h*h].reshape(-1,h).max(1);a=np.zeros(len(m));v=0
for k,x in enumerate(m):
    y=min(1,x/.12);v=v+(y-v)*(.35 if y>v else .035);a[k]=v
duck=np.interp(np.arange(N),np.arange(len(a))*h,a)[:,None]
mus=filt(music,lo=38);mus=np.tanh(mus*.9)/.9
M_=mus*(1-.55*duck)*.40;X_=np.tanh(sfx*.55)*(1-.45*duck)*.80;V_=vox*1.25
rm=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
bp=lambda x:filt(x,250,5000)   # compare in the speech band
bM,bV=bp(M_+X_),bp(V_);out=[]
for c in C:
    p,q=int(c['a']*SR),int(c['b']*SR);d=rm(bV[p:q])-rm(bM[p:q]);out.append((c['i'],round(d,1)))
    if d<9:   # keep speech at least 9 dB over the bed
        k=10**((d-9)/20);w=np.ones(N);w[p:q]=k;w=np.convolve(w,np.ones(2400)/2400,'same')[:,None];M_*=w;X_*=w
print('SNR',out)
mix=M_+X_+V_
mix[int((T-.12)*SR):]*=np.linspace(1,0,len(mix)-int((T-.12)*SR))[:,None]
wavfile.write('mix_raw.wav',SR,mix.astype(np.float32))
def lufs(f):
    r=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;z=r[r.rindex('Summary'):];return float(z.split('I:')[1].split()[0]),float(z.split('Peak:')[1].split()[0]),float(z.split('LRA:')[1].split()[0])
g=-14-lufs('mix_raw.wav')[0]
for _ in range(3):
    subprocess.run(['ffmpeg','-y','-v','error','-i','mix_raw.wav','-af',f'volume={g}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=80:level=false,aresample=48000','-ar','48000','-c:a','pcm_s24le','mix.wav'],check=True);L=lufs('mix.wav');g+=-14-L[0]
print('LUFS,peak,LRA',L)
