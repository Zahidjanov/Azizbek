# builds timeline: trims silence around each voice, applies character fx, outputs dry wavs + tl.json
import json,subprocess,numpy as np,os
from scipy.io import wavfile
from script import L
SR=48000
os.makedirs('w',exist_ok=True)
def load(f,af='anull'):
    b=subprocess.run(['ffmpeg','-v','error','-i',f,'-af',af,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(b,np.float32).copy()
def squeeze(a,mx):
    # shorten pauses inside a line; returns audio and a time map
    h=int(.01*SR);n=len(a)//h;q=np.array([np.abs(a[k*h:(k+1)*h]).max()<.012 for k in range(n)]);out=[];mp=[];k=0;pos=0
    while k<n:
        j=k
        while j<n and q[j]==q[k]: j+=1
        L_=(j-k)*.01;keep=j
        if q[k] and L_>mx and k>0 and j<n: keep=k+int(mx*100)
        seg=a[k*h:keep*h].copy()
        if keep<j:
            f=min(len(seg),480);seg[-f:]*=np.linspace(1,0,f)
        mp.append((k*.01,pos/SR,len(seg)/SR));out.append(seg);pos+=len(seg);k=j
    out.append(a[n*h:]);return np.concatenate(out),mp
def tmap(mp,x):
    r=x
    for o,p,l in mp:
        if x>=o: r=p+min(x-o,l)
    return r
import difflib,re
def clean(x): return re.sub(r"[^\w]","",x.lower().replace('‘','').replace("'",''))
def align(cap,ws):
    tk=cap.split();sm=difflib.SequenceMatcher(None,[clean(x) for x in tk],[clean(w[0]) for w in ws],autojunk=False);out=[]
    for op,i0,i1,j0,j1 in sm.get_opcodes():
        if i1==i0: continue
        if op=='equal':
            for k in range(i1-i0): out.append([tk[i0+k],ws[j0+k][1],ws[j0+k][2]])
        else:
            if j1>j0: s,e=ws[j0][1],ws[j1-1][2]
            else: s=out[-1][2] if out else 0;e=s+.2
            for k in range(i1-i0): out.append([tk[i0+k],s+(e-s)*k/(i1-i0),s+(e-s)*(k+1)/(i1-i0)])
    return out
C=[];t=.1
for i,(s,tx,r,p,g,c) in enumerate(L):
    f='vo/34.mp3' if s=='E' else f'vo/{i}.mp3'
    a=load(f); e=np.abs(a); k=np.where(e>.012)[0]; s0=max(0,k[0]-int(.03*SR)); s1=min(len(a),k[-1]+int(.09*SR))
    a=a[s0:s1].copy(); a,mp=squeeze(a,.30 if s in 'NPAC' else .42 if s!='E' else 9)
    a/= (np.sqrt(np.mean(a[np.abs(a)>.02]**2))+1e-9)/.13
    wavfile.write(f'w/{i}.wav',SR,a.astype(np.float32)); d=len(a)/SR; off=s0/SR
    if s=='E': ws=json.load(open('vo/34w.json')) if os.path.exists('vo/34w.json') else []
    else: ws=json.load(open(f'vo/{i}.json'))['w']
    ws=[[w,tmap(mp,max(0,o-off)),tmap(mp,max(0,o-off)+du)] for w,o,du in ws]
    ws=align(c or tx,ws)
    e30=[round(float(min(1,np.sqrt(np.mean(a[int(k*SR/30):int((k+1)*SR/30)]**2))/.16)),2) for k in range(int(d*30)+1)]
    C.append(dict(i=i,s=s,cap=c or tx,a=round(t,3),b=round(t+d,3),ws=[[w,round(x,3),round(y,3)] for w,x,y in ws],env=e30)); t+=d+g
json.dump(dict(C=C,T=round(t,3)),open('tl.json','w'),ensure_ascii=False)
print('T',t); print([ (c['i'],c['a']) for c in C])
