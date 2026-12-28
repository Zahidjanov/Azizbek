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

def giggle(d):   # reversed-free cloud of tiny bells: stolen smiles
    x=np.zeros((int(d*SR),2))
    for n in range(int(d*7)):
        y=bell(mid(rng.choice([72,76,79,81,84,88])),.7)*rng.uniform(.2,.6);p=rng.uniform(-.8,.8);a=rng.integers(0,max(1,len(x)-2000));m_=min(len(y),len(x)-a);x[a:a+m_]+=np.stack([y*(1-p)/2,y*(1+p)/2],1)[:m_]
    return fade(verb(x,2,.6),.4,.3)
lul=[(0,76),(.5,75),(1,72),(1.5,71),(2,69),(2.75,72),(3.25,71),(3.75,68)]        # weeping lullaby (original)
def lullaby(q,g=.34,fn=box_,tr=0):
    for i,(o,m) in enumerate(lul):add(music,q+o,verb(fn(mid(m+tr)*(1+.003*np.sin(i*2)))if fn is box_ else fn(m+tr),2.2,.6),g,.2*np.sin(i))
add(music,0,drone(A(3)+.3,43.6,.24,.2));lullaby(.3,.30);lullaby(A(2),.26)
add(music,A(3),drone(A(4)-A(3)+.3,46.2,.2,.3))
for i in range(int((W(3,6)-A(3))/.2)):
    q=A(3)+i*.2;add(music,q,boom(.3,54),.3 if i%4==0 else 0);tb=tt(.16);add(music,q,filt(np.sign(np.sin(2*np.pi*[55,55,65.4,55][i%4]*tb)),hi=800)*np.exp(-tb*13),.13)
# grey world: slow sad piano
gp=[(45,57,60,64),(41,57,60,65),(48,55,60,64),(43,55,59,62)];n=0;q=A(4)
while q<A(10)-.3:
    c=gp[n%4];add(music,q,pad(c,3.2,.05),.7)
    for i,o in enumerate((0,.62,1.24,1.86)):add(music,q+o,pno([c[2]+12,c[3]+12,c[2]+12,c[1]+12][i],2.0,.26),.42,.2*(-1)**i)
    q+=2.6;n+=1
# mystery, cell
add(music,A(10),drone(A(13)-A(10)+.3,55,.16));lullaby(A(11)+.1,.26,box_,-5);add(music,A(13),drone(A(15)-A(13)+.3,49,.22,.3))
for k in range(int((A(15)-A(13))/.5)):add(sfx,A(13)+k*.5,tick(2500 if k%2 else 2000),.16)
# vault: conflict
add(music,A(15),drone(A(18)-A(15)+.2,41.2,.27,.25));add(sfx,A(15)-.1,giggle(A(16)-A(15)+.2),.55)
q=A(16)
while q<A(18)-.2:add(music,q,boom(.5,46),.5);add(music,q+.21,boom(.3,60),.3);q+=.62
# reconciliation: from single notes to full
P=[(A(18)-.05,(45,57,60,64)),(A(18)+1.6,(41,57,60,65)),(A(20)-.25,(48,55,60,64)),(A(20)+1.3,(43,55,59,62)),(A(21)-.1,(45,57,60,64)),(A(21)+1.4,(41,53,60,65)),(A(22)-.2,(48,60,64,67)),(A(22)+1.4,(43,59,62,67)),(A(23)-.05,(53,60,65,69)),(W(23,3),(48,60,64,67,72)),(A(24)-.05,(53,60,65,69,72)),(W(24,2),(48,55,64,67,76))]
for n,(q,c) in enumerate(P):
    e=P[n+1][0] if n<len(P)-1 else A(25)+.1
    if q<A(19)-.05: e=min(e,A(19)-.05)
    add(music,q,pad(c,e-q+1.1,.06),.6+.04*n);st=.44 if n<6 else .22
    for i in range(int((e-q)/st)):add(music,q+i*st,pno([c[1]+12,c[2]+12,c[3]+12,c[2]+12,c[-1]+12,c[3]+12][i%6],1.5,.22),.40+.02*n,.25*(-1)**i)
    if n>=9:add(music,q,boom(1.2,46),.45)
for i,(o,m) in enumerate(lul[:5]):add(music,A(26)+o*.55,pno([76,79,84,83,79][i],2.4,.3),.5)
for q,c in ((A(26)-.05,(53,60,65,69)),(A(26)+1.5,(48,55,64,67))):add(music,q,pad(c,2.6,.06),.9)
# party tune
P0=A(27)-.12;P1=T-1.2;bt=60/132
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

pb=verb(pb,1.2,.18)[:int((P1-P0+.6)*SR)];pb=fade(pb,.01,.5);add(music,P0,pb,.50)
# ---------- sfx
S=lambda t,x,g=1.,p=0.:add(sfx,t,x,g,p)
S(0,hit(),.7);S(W(0,5)-.05,whoosh(.4),.4);S(W(0,5)+.12,hit(1.5),.4);S(W(1,3)-.04,whoosh(.5,600,6000),.9);S(W(1,3)+.02,giggle(.8),.7);S(W(1,3)+.1,boom(1.2,42),.7);S(A(2)-.12,hit(),.5);S(A(2)+.3,sob(2.4),.8)
q=A(3)
while q<W(3,6)-.05:S(q,step(),.7);q+=np.pi/15
S(W(3,6)-.05,sob(B(3)-W(3,6)+.5),1.4)
S(A(4)-.05,boom(1.6,40),.7);d=1.3;tq=tt(d);S(A(4),np.sin(2*np.pi*np.cumsum(620-380*tq/d)/SR)*np.exp(-tq*.8)*.18,.7)
S(A(5)+.1,sob(1.6),.4);S(W(6,1)-.1,np.sin(2*np.pi*np.cumsum(480*np.exp(-tt(.9)*1.6))/SR)*np.exp(-tt(.9)*2)*.4,.8);S(A(6),squish(),.6);S(W(6,2)+.3,squish(),.4)
S(A(7)-.05,growl(1.9,.5),.5);S(A(7),sob(1.8),.5)
S(A(8)+.1,pop(),.5);S(W(8,4),pop(),.6);S(W(8,4)+.05,ding(),.35);S(A(8),sob(B(8)-A(8)),1.0)
S(A(9)-.05,whoosh(.6,200,1500),.4);S(W(9,4),heart(),.6)
for i in range(4):S(A(10)+.1+i*.45,step(),.5)
S(W(12,0)-.1,static(.2),.5);S(W(12,5)-.06,hit(2),1);S(W(12,5)-.05,verb(sum(np.sin(2*np.pi*f*tt(1.1))*np.exp(-tt(1.1)*(4+k)) for k,f in enumerate((1244,1661,2093,2793,3520)))*.12+filt(ns(1.1),lo=3000)*np.exp(-tt(1.1)*14)*.4,2,.5),.9)
S(A(14)-.06,alarm(1.5),.45);S(A(14)-.08,door(.9),.9);S(A(14),hit(1.6),.6);S(A(15)-.2,whoosh(1.1,100,900),.8)
S(A(16)-.08,scare(1.3),.4);S(A(17)-.05,boom(2.4,36),1);rq=tt(B(17)-A(17));S(A(17),fade(filt(ns(B(17)-A(17)),30,160)*2.2,.1,.3),.8);S(W(17,2),riser(B(17)-W(17,2)),.6)
S(A(19)-.08,hit(1.8),.9);S(A(19),scare(1.2),.3);S(A(20)+1.6,ding(),.3);S(A(20)+.1,sob(1.2),.25)
S(W(21,5)-.05,ding(),.4);S(A(23)-.1,riser(W(23,3)-A(23)+.05),.8);S(W(23,3)-.03,hit(2.4),.7);S(W(23,3),giggle(1.4),.9)
for i in range(16):S(A(24)+i*.09,bell(mid([72,76,79,84][i%4]+12*(i//8)),.7),.3,(i%5-2)*.2)
S(A(24),giggle(B(24)-A(24)+.4),.8);S(W(24,2)-.05,whoosh(.6,400,6000),.8);S(W(24,2)+.35,squish(),.8);S(W(24,2)+.35,pop(),.7)
S(A(25)-.05,growl(1.2,.7),.5);S(A(25)+.5,squish(),.5);S(W(26,2),ding(),.4);S(W(26,4),box_(mid(69)),.6)
S(P0,pop(),1);S(P0+.08,pop(),.8,.4)
for f in range(6):S(A(27)+.4+f*.8,fw(),.55,(-.5,.5,-.3,.4,0,-.2)[f])
S(W(28,1)-.1,ding(),.5);S(A(29)-.3,whoosh(.3),.5);S(A(29)-.03,pop(),.9);S(A(29)+.1,fw(),.4)
TE=B(29)+.75;S(TE,boom(1.2,50),.8);S(TE,ding(),.7);S(TE+.35,pop(),.6)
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
        x=ff(i,'highpass=f=80,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1.2:g=2.5,'+comp);inn=i in(24,26,27,28);x=verb(x,.5,.06 if inn else .10)
        if i<2 or i in(9,20,21):x=verb(ff(i,'highpass=f=80,equalizer=f=200:t=q:w=1:g=3,'+comp),1.6,.22)
    elif s=='A':x=verb(np.tanh(ff(i,comp)*1.9),1.1,.3);g=1.05
    elif s=='H':a=ps(i,-1.2);x=verb(mixv(a,filt(ps(i,-5),hi=1200)*.3),1.8,.24);g=1.1
    elif s=='Z':
        import shutil;a=ff(i,comp);b=subprocess.run(['ffmpeg','-v','error','-i','vo/29b.mp3','-af','silenceremove=start_periods=1:start_threshold=-40dB,'+comp,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout;b=np.frombuffer(b,np.float32);b=b/(np.abs(b).max()+1e-9)*np.abs(a).max();x=verb(mixv(a*.8,b*.8),1.2,.2)
    elif s=='X':
        a=ff(i,comp);x=np.tanh(filt(mixv(a,ps(i,-3)*.5),380,3100,3)*4.2)*.33;x=verb(x,.4,.08)
    elif s=='Q':x=verb(ff(i,'highpass=f=90,'+comp),.6,.08)
    elif s=='F':a=ps(i,-1.2);x=verb(mixv(a,ps(i,-5)*.35,np.concatenate([np.zeros(int(.03*SR)),ps(i,3)*.18])),2.8,.4);g=1.1
    elif s=='m':a=ff(i,comp+',volume=0.8');x=verb(mixv(a*.9,ps(i,-2)*.3),2.2,.25)
    elif s=='P':x=np.tanh(filt(ff(i,comp),380,3100,3)*4.2)*.33;x=verb(x,.3,.05)
    elif s=='O':a=ff(i,comp);x=verb(filt(mixv(a,ps(i,-.4)*.4),hi=2100),2.0,.45,lp=2500);g=1.25
    elif s=='C':a=ff(i,comp);tq=np.arange(len(a))/SR;b=ps(i,-3.5);x=mixv(a*(.8+.2*np.sin(2*np.pi*33*tq)),b*.6,np.concatenate([np.zeros(int(.018*SR)),ps(i,.5)*.45]));x=verb(np.tanh(x*1.3)*.75,1.5,.28)
    elif s=='M':a=ff(i,comp);x=mixv(a*.75,ps(i,-3)*.7,np.concatenate([np.zeros(int(.022*SR)),ps(i,.25)*.35]));x=verb(x*.75,2.0 if i<24 else .9,.3 if i<24 else .13)
    elif s=='D':a=ps(i,-1.6);x=verb(mixv(a,filt(ps(i,-6),hi=900)*.4)*.9,1.6,.22 if i<24 else .1)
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
