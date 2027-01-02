"""텐북 듣기 소리 만들기: python make.py psy01  → out/ 에 목소리별 쪽 소리와 시각표
목소리: Supertonic 3 (Supertone Inc.) / 실행과 받아쓰기 점검: sherpa-onnx"""
import sys,json,os,re,subprocess,time,glob,multiprocessing as mp
import numpy as np, sherpa_onnx
from norm import spoken,norm
V={'f5':4,'m5':9}; SR=44100
T=glob.glob('model/sherpa-onnx-supertonic-3*/')[0]; K=glob.glob('model/sherpa-onnx-zipformer-korean*/')[0]
def tts():
    return sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(supertonic=sherpa_onnx.OfflineTtsSupertonicModelConfig(duration_predictor=T+'duration_predictor.int8.onnx',text_encoder=T+'text_encoder.int8.onnx',vector_estimator=T+'vector_estimator.int8.onnx',vocoder=T+'vocoder.int8.onnx',tts_json=T+'tts.json',unicode_indexer=T+'unicode_indexer.bin',voice_style=T+'voice.bin'),num_threads=1,provider='cpu')))
def asr():
    return sherpa_onnx.OfflineRecognizer.from_transducer(encoder=K+'encoder-epoch-99-avg-1.int8.onnx',decoder=K+'decoder-epoch-99-avg-1.int8.onnx',joiner=K+'joiner-epoch-99-avg-1.int8.onnx',tokens=K+'tokens.txt',num_threads=1)
def say(t,x,s,steps):
    g=sherpa_onnx.GenerationConfig(); g.sid=s; g.num_steps=steps; g.speed=1.05; g.extra={"lang":"ko"}
    return np.array(t.generate(x,g).samples,dtype=np.float32)
def hear(r,w):
    s=r.create_stream(); s.accept_waveform(SR,w); r.decode_stream(s); return s.result.text
def cer(a,b):
    f=lambda x:re.sub(r'[^가-힣a-zA-Z0-9]','',x); a,b=f(a),f(b); p=list(range(len(b)+1))
    for i,c in enumerate(a):
        q=[i+1]
        for j,e in enumerate(b): q.append(min(p[j+1]+1,q[j]+1,p[j]+(c!=e)))
        p=q
    return p[-1]/max(1,len(a))
def trim(w):
    a=np.abs(w); i=np.where(a>max(.006,a.max()*.012))[0]
    if len(i)==0: return w
    w=w[max(0,i[0]-int(.03*SR)):min(len(w),i[-1]+int(.09*SR))].copy(); f=int(.008*SR); w[:f]*=np.linspace(0,1,f); w[-f:]*=np.linspace(1,0,f); return w
def encode(w,out):
    raw=w.astype(np.float32).tobytes(); base=['ffmpeg','-hide_banner','-nostats','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-']
    def lufs(g): 
        e=subprocess.run(base+['-af',f'volume={g:.2f}dB,alimiter=limit=0.8:attack=3:release=60:level=false,ebur128=framelog=quiet','-f','null','-'],input=raw,capture_output=True).stderr.decode(); return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1])
    g=-16.5-lufs(0); g+=-16.5-lufs(g)
    subprocess.run(base+['-af',f'volume={g:.2f}dB,alimiter=limit=0.8:attack=3:release=60:level=false','-c:a','libopus','-b:a','32k','-application','audio','-ar','48000',out],input=raw,check=True,capture_output=True)
G={}
def init(): G['t']=tts(); G['r']=asr()
def page(job):
    bid,v,p,us=job; t0=time.time(); out=[np.zeros(int(.25*SR),np.float32)]; pos=len(out[0]); st=[]; bad=[]; E=C=0
    for u in us:
        st.append(round(pos/SR,2))
        for x,gap in spoken(u,bid):
            best=None
            for steps in (8,10,7,12):
                w=say(G['t'],x,V[v],steps)
                if len(w)==0: continue
                w=trim(w); h=hear(G['r'],w); c=cer(x,norm(h)) if h else 1
                if best is None or c<best[0]: best=(c,w,h)
                if best[0]<=.2 or (len(x)<9 and best[0]<=.5): break
            if best is None: raise RuntimeError('소리 없음: '+x)
            L=len(re.sub(r'\W','',x)); E+=best[0]*L; C+=L
            if best[0]>.3: bad.append([p,round(best[0],2),x,best[2]])
            out+=[best[1],np.zeros(int(gap*SR),np.float32)]; pos+=len(out[-1])+len(out[-2])
    w=np.concatenate(out); encode(w,f'out/{bid}_{v}_{p:02d}.ogg')
    print(bid,v,p,round(len(w)/SR/60,1),'분',round(E/max(1,C),3),len(bad),round(time.time()-t0),'s',flush=True)
    return v,p,{'d':round(len(w)/SR,2),'t':st},E,C,bad
if __name__=='__main__':
    bid=sys.argv[1]; bk=json.load(open(f'books/{bid}.json')); os.makedirs('out',exist_ok=True)
    jobs=[(bid,v,i+1,us) for v in V for i,us in enumerate(bk['pages'])]
    with mp.get_context('spawn').Pool(os.cpu_count(),init) as P: R=P.map(page,jobs,chunksize=1)
    log={'id':bid}
    for v in V:
        r=sorted([x for x in R if x[0]==v],key=lambda x:x[1]); assert len(r)==10
        json.dump([x[2] for x in r],open(f'out/{bid}_{v}.json','w'),separators=(',',':'))
        log[v]={'cer':round(sum(x[3] for x in r)/sum(x[4] for x in r),4),'bad':[b for x in r for b in x[5]]}
    json.dump(log,open(f'out/{bid}_log.json','w'),ensure_ascii=False)
