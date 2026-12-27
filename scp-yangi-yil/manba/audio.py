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
add(music,0,drone(A(2)+.3,49,.24));add(music,A(2),drone(A(9)-A(2)+.2,55,.15));add(music,A(9),drone(A(12)-A(9)+.8,46.2,.27,.3));add(music,A(12)+.7,drone(A(21)-A(12)+2,49,.24,.2))
t=tt(3);pd=[220,261.6,329.6]
for i in range(2,6):  # soft uneasy pads in intro of story
    x=sum(np.sin(2*np.pi*f*t+i)*.05 for f in pd)*np.sin(np.pi*t/3)**2;add(music,A(i),verb(x,2,.6),.7)
for k in range(int((A(5)+1-A(3))*2)): add(sfx,A(3)+k*.5,tick(2600 if k%2 else 2100),.11,.3)
# chase pulse
beat=60/138;s=A(18)+.1
k=0
while s+k*beat/2<W(21,2)-.1:
    q=s+k*beat/2
    if k%2==0:add(music,q,boom(.35,52),.42)
    tb=tt(.16);nt=[55,55,65.4,55,58.3,55,51.9,55][k%8];add(music,q,filt(np.sign(np.sin(2*np.pi*nt*tb)),hi=700)*np.exp(-tb*12),.2)
    if k%4==2:add(music,q,filt(ns(.18),900,6000)*np.exp(-tt(.18)*26),.16)
    k+=1
for a,b in((A(13),A(18)),):
    q=a
    while q<b: add(music,q,heart(),.4);q+=.92
q=W(21,2)-.1
for k in range(6):add(music,q+k*.32,heart(),.5)
# party tune (original)
P0=A(22)-.06;P1=W(31,6)+.55;bt=60/132;mid=lambda m:440*2**((m-69)/12)
mel=[[72,76,79,76],[81,79,76,None],[74,77,81,77],[79,76,72,None],[72,76,79,84],[83,81,79,77],[76,79,74,77],[72,None,79,84]]
ch=[(48,60,64,67),(45,60,64,69),(50,62,65,69),(48,60,64,67),(48,60,64,67),(53,60,65,69),(43,59,62,67),(48,60,64,67)]
pb=np.zeros((int((P1-P0+3)*SR),2),np.float32)
def pa(tm,x,g,p=0):
    i=int(tm*SR);x=np.stack([x*min(1,1-p),x*min(1,1+p)],1);n=min(len(x),len(pb)-i)
    if n>0:pb[i:i+n]+=x[:n]*g
nb=int((P1-P0)/bt)+4
for b in range(nb):
    bar=(b//4)%8;c=ch[bar];tm=b*bt;m=mel[bar][b%4]
    if m:pa(tm,bell(mid(m)),.62,.15);pa(tm,bell(mid(m+12),.8),.16,-.3)
    if m and b%4==1 and b//4%2==0:pa(tm+bt/2,bell(mid(m+3 if m%12 in(4,9) else m+2),.7),.0)
    tb=tt(.32);pa(tm,(np.sin(2*np.pi*mid(c[0] if b%2==0 else c[0]+7)*tb)+.3*np.sin(4*np.pi*mid(c[0] if b%2==0 else c[0]+7)*tb))*np.exp(-tb*7),.42)
    for n in c[1:]:
        tp=tt(.2);pa(tm+bt/2,filt(np.sign(np.sin(2*np.pi*mid(n)*tp))*.5,hi=2200)*np.exp(-tp*14),.13,.2)
    if b%2==0:pa(tm,boom(.3,58),.5)
    else:pa(tm,filt(ns(.2),1200,7000)*np.exp(-tt(.2)*24),.26)
    for h in(0,.5):
        x=sum(np.sin(2*np.pi*f*tt(.12)) for f in(5200,6350,7480,8800))*np.exp(-tt(.12)*34)*.06+filt(ns(.12),lo=6000)*np.exp(-tt(.12)*40)*.08;pa(tm+h*bt,x,.9 if h else .6,-.35)
pb=verb(pb,1.2,.18)[:int((P1-P0+3)*SR)]
# tape stop at the radio moment
i0=int((W(31,6)-.05-P0)*SR);n=int(1.15*SR);sp=np.linspace(1,0,n)**1.0;pos=i0+np.cumsum(sp);sl=np.stack([np.interp(pos,np.arange(len(pb)),pb[:,c]) for c in(0,1)],1)*np.linspace(1,.2,n)[:,None]
add(music,P0,np.concatenate([pb[:i0],sl]),.50)
add(music,W(31,6)+.6,drone(T-W(31,6)-1.0,43.6,.28,.15))
# broken music box of the same tune in the end
seq=[72,76,79,76,81,79,76,None,74,77,81,77,79,76,72]
q=A(33)+.2
for i,m in enumerate(seq):
    if m:add(music,q,verb(box_(mid(m-1)*(1+.006*np.sin(i*2.3))),2.2,.6),.30,.2*np.sin(i))
    q+=.44+.018*i
    if q>B(34)-.2:break
# ---------- sfx cues
S=lambda t,x,g=1.,p=0.:add(sfx,t,x,g,p)
S(0,hit(),.75);S(W(0,4)-.05,whoosh(.5),.5);S(W(0,4)+.2,hit(1.6),.4)
for i in range(5):S(W(1,1)+i*.07,pop(),.18,(i-2)*.2);S(W(1,4)+i*.12,whoosh(.4,700,5000),.35,(i-2)*.2)
S(W(1,5)+.2,squish(),.7);S(A(2)-.25,whoosh(.45),.5)
q=A(2);
while q<A(3)-.1:S(q,step(),.4);q+=np.pi/7
S(W(2,4),pop(),.35);S(A(3)-.1,clunk(),.25);S(W(3,7)-.1,hit(1.8),.35)
S(A(4)-.22,static(.25),1.2);S(A(4),static(B(4)-A(4),.05),1);S(B(4),static(.15),1.2);S(A(4)-.2,tick(1500),.6)
for i in range(3):S(B(5)+.02+i*.17,knock(),1.0)
S(A(6)+1.1,whoosh(1.2,80,500),.5)
for i in range(8):S(W(6,3)+i*.07,tick(900+rng.random()*500),.5)
S(W(6,1),verb(filt(ns(.7),500,1300)*np.sin(np.pi*tt(.7)/.7)*(np.sin(2*np.pi*17*tt(.7))>0)*.3,1,.5),.5)
S(A(7),heart(),.8);S(A(7)+.8,heart(),.8);S(A(8)-.05,ding(),.35);S(W(8,4)-.1,static(.25),1.6);S(W(8,4),static(2,.035),1);S(W(8,4)+1.0,scare(),.62)
S(A(9)-.1,whoosh(.3),.6);S(A(10)-.12,static(.3),1.3);S(A(10)-.1,hit(1.4),.45);S(W(11,2),static(.2),1.1);S(A(11)+1,riser(A(12)-A(11)-1),.5)
for i in range(9):S(A(12)+.12+i*.075,clunk(),.42,(i%2-.5)*.5)
S(A(12)+.8,boom(1.4,40),.7);S(W(12,2)-.05,door(1.5),1.2);S(W(12,2)+.1,alarm(A(14)-W(12,2)),.35)
S(A(13),hit(),.5);S(W(13,4)-.05,whoosh(.25),.6);S(W(13,5),verb(filt((rng.random(int(.3*SR))>.99)*rng.standard_normal(int(.3*SR))*5,500,5000)*np.exp(-tt(.3)*9)+boom(.3,80)*.8,.8,.3),.9)
b1=W(14,3)+.1;S(b1,verb(filt(ns(.35),100,700)*np.hanning(int(.35*SR)),1,.4),1.4);S(B(14)+.13,scare(1.9),1.0)
S(A(15)-.1,sob(B(15)-A(15)+.3),1.5);S(W(15,3),riser(B(15)+.22-W(15,3)),1.0);S(B(15)+.22,boom(.5,60),.6)
S(A(16)-.15,whoosh(.9,120,900),.7);S(A(16)+1.1,hit(1.8),.3)
for i in range(6):S(A(17)+.2+i*.55,step(),.55)
S(A(18)+.12,boom(1.5,42),.8);S(A(18)+.3,growl(1.6,.5),.5);S(W(18,4)-.1,growl(1.9),.95)
q=A(19)
while q<W(19,2):S(q,step(),.75);q+=np.pi/15
S(A(19),whoosh(.5),.5);S(W(19,2)-.05,boom(.6,70),.9);S(W(19,4)-.1,hit(),.7);S(W(19,4),growl(1.3,.5),.4)
S(A(20)-.1,whoosh(1,100,800),.6)
for k in(2,3,4):S(W(21,k)-.05,hit(1.3),.42)
S(W(21,2),riser(A(22)-W(21,2)-.12),.9)
S(P0,pop(),1.);S(P0+.06,pop(),.8,-.4);S(P0+.14,pop(),.8,.4)
def horn():t=tt(.7);f=440*(1+.02*np.sin(2*np.pi*9*t));return verb(filt(np.sign(np.sin(2*np.pi*np.cumsum(f+90*np.minimum(1,t*6))/SR)),600,3800)*np.sin(np.pi*t/.7)**.5*.3,.8,.2)
S(P0+.2,horn(),.45);cr=filt(rng.standard_normal((int(1.8*SR),2)),700,4500)*(rng.random((int(1.8*SR)//300+1,1))**2).repeat(300,0)[:int(1.8*SR)]*np.sin(np.pi*tt(1.8)/1.8)[:,None]*.5;S(P0+.15,cr,.42)
S(W(23,1)-.05,ding(),.4);S(A(24)-.1,whoosh(),.3);S(W(24,4),ding(),.25);S(A(25)-.05,squish(),.5);S(W(25,5),ding(),.4)
for i,x in enumerate((W(26,3)+.1,W(26,4)+.15,W(26,5)+.2,W(26,6)+.35,B(26))):S(x,verb(bell(mid([72,76,79,84,88][i]),1),1,.25),.75);S(x-.08,whoosh(.2),.35)
S(W(27,2)-.2,whoosh(),.35);S(W(27,2)+.1,ding(),.5);S(A(28)-.05,growl(.9,.6),.4);S(W(28,2)+.25,verb(filt(ns(.9),300,1600)*np.sin(np.pi*tt(.9)/.9)*.35,.5,.2),.7);S(B(28)+.02,ding(),.5)
for i in range(5):S(A(29)+.15+i*.26,squish(),.5,(i-2)*.15)
S(W(29,3),squish(),.9)
for i in range(6):S(W(29,3)+i*.09,bell(mid(84+2*i),.5),.3,(i-3)*.15)
for f in range(5):S(A(30)+.4+f*.85,fw(),.55,(-.5,.5,-.3,.4,0)[f])
S(A(30)-.1,ding(),.6)
S(W(31,6)-.05,static(.4),1.5);S(A(32)-.2,static(.2),1.3);S(A(32),static(B(33)-A(32),.045),1)
for i in range(5):S(A(32)+.1+i*.18,clunk(),.2+.05*i)
S(W(32,1)-.1,tick(1500),.6);S(W(32,3),boom(1.6,40),.6);S(A(33)-.1,boom(1.8,38),.7);S(B(33)+.1,heart(),.7);S(B(33)+.9,heart(),.8)
t_=tt(1.3);S(A(34)-.2,verb(filt(ns(1.3),90,480)*np.sin(np.pi*t_/1.3)*(1+np.sin(2*np.pi*21*t_))*.4,1,.4),.8);S(W(34,0)-.06,hit(1.8),.6);S(W(34,1)-.06,scare(1.2),.22)
S(W(34,5)-.2,riser(B(34)-W(34,5)),.5)
for i in range(5):S(W(34,9)+i*.11,tick(1900),.7)
S(B(34)+.02,hit(1.5),.9);S(B(34)+.02,static(1.1,.07),1)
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
        x=ff(i,'highpass=f=80,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1.2:g=2.5,'+comp);inn=22<=i<=31;x=verb(x,.5,.06 if inn else .10)
        if i<2 or i in(7,14,21):x=verb(ff(i,'highpass=f=80,equalizer=f=200:t=q:w=1:g=3,'+comp),1.6,.22)
    elif s=='A':x=verb(np.tanh(ff(i,comp)*1.9),1.1,.3);g=1.05
    elif s=='P':x=np.tanh(filt(ff(i,comp),380,3100,3)*4.2)*.33;x=verb(x,.3,.05)
    elif s=='O':a=ff(i,comp);x=verb(filt(mixv(a,ps(i,-.4)*.4),hi=2100),2.0,.45,lp=2500);g=1.25
    elif s=='C':a=ff(i,comp);tq=np.arange(len(a))/SR;b=ps(i,-3.5);x=mixv(a*(.8+.2*np.sin(2*np.pi*33*tq)),b*.6,np.concatenate([np.zeros(int(.018*SR)),ps(i,.5)*.45]));x=verb(np.tanh(x*1.3)*.75,1.5,.28)
    elif s=='M':a=ff(i,comp);x=mixv(a*.75,ps(i,-3)*.7,np.concatenate([np.zeros(int(.022*SR)),ps(i,.25)*.35]));x=verb(x*.75,2.0 if i<22 else .9,.3 if i<22 else .13)
    elif s=='D':a=ps(i,-1.6);x=verb(mixv(a,filt(ps(i,-6),hi=900)*.4)*.9,1.6,.22 if i<22 else .1)
    elif s=='R':a=ps(i,-5.5);tq=np.arange(len(a))/SR;x=np.tanh(mixv(a*(.65+.35*np.sin(2*np.pi*38*tq)),ps(i,-9)*.8)*2.2)*.62;x=verb(x,1,.2);g=1.05
    elif s=='L':x=np.zeros((int(1.3*SR),2))
    else:a=ff(i,'highpass=f=60,equalizer=f=150:t=q:w=1:g=3,'+comp);x=verb(mixv(a,filt(ps(i,-6),hi=1800)*.35),1.8,.16);g=1.15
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
