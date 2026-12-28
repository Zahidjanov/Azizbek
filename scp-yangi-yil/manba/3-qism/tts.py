import certifi; certifi.where=lambda:"/root/.ccr/ca-bundle.crt"
import asyncio,edge_tts,json,os,hashlib,sys
from script import L
os.makedirs('vo',exist_ok=True)
sem=asyncio.Semaphore(3)
async def one(i,l):
    s,t,r,p,g,c=l
    if s=='E': return
    v='uz-UZ-MadinaNeural' if s in 'POQFZ' else 'uz-UZ-SardorNeural'
    h=hashlib.md5(repr((v,t,r,p)).encode()).hexdigest()
    f=f'vo/{i}.json'
    if os.path.exists(f) and json.load(open(f))['h']==h: return
    for k in range(6):
        try:
            async with sem:
                async def run():
                    b=b'';w=[]
                    async for x in edge_tts.Communicate(t,v,rate=f'{r:+d}%',pitch=f'{p:+d}Hz',boundary="WordBoundary").stream():
                        if x['type']=='audio': b+=x['data']
                        else: w.append([x['text'],x['offset']/1e7,x['duration']/1e7])
                    return b,w
                b,w=await asyncio.wait_for(run(),25)
            open(f'vo/{i}.mp3','wb').write(b); json.dump({'h':h,'w':w},open(f,'w'),ensure_ascii=False); return
        except Exception as e: print(i,k,type(e).__name__); await asyncio.sleep(2)
    print('FAIL',i)
async def m(): await asyncio.gather(*[one(i,l) for i,l in enumerate(L)])
asyncio.run(m())
