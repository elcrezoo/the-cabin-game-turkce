import extract as X,re,json,struct,collections,time
from multiprocessing import Pool
SK=re.compile(r'/(Textures?|Texures|Mesh(es)?|Materials?|Wavs?|WAV|Sounds?|SoundWaves|SoundCues|AmplifyLUTPack|Clouds|Animations?|Anims?)/|(_Cue|_wav|_N|_M|_MI|_BC|_ORM|_Icon)\.uasset$|/(T|SM|SK|M|MI|A|S|WAV|Wav|CUE)_[^/]*$',re.I)
KEEP=re.compile('Widget|WBP|_BP|HUD|Card|Lobby|Menu|_DT|Struct',re.I)
def fs(b,p):
    l,=struct.unpack_from('<i',b,p); p+=4
    if l==0: return ''
    if 0<l<20000 and p+l<=len(b) and b[p+l-1]==0: return b[p:p+l-1].decode('latin1')
    if -20000<l<0 and p-2*l<=len(b): return b[p:p-2*l-2].decode('utf-16le')
    raise ValueError
key=re.compile(rb'\x21\0\0\0[0-9A-F]{32}\0'); bk=re.compile(rb'\x1f([0-9A-F]{32})\0(?:\x1f([^\0]*)\0)?')
def job(a):
    f,i=a; out=[]; raw=[]
    try: b=X.read(i)
    except Exception as e: return f,out,raw,str(e)
    for m in key.finditer(b):
        try: src=fs(b,m.end())
        except Exception: continue
        ns=None
        for L in range(80):
            q=m.start()-4-L
            if q<5: break
            if struct.unpack_from('<i',b,q)[0]==L and (L==0 or b[m.start()-1]==0): ns=b[q+4:m.start()].rstrip(b'\0').decode('latin1'); break
        out.append((ns,m[0][4:-1].decode(),src,'data'))
    for m in bk.finditer(b):
        e=m.start(); src=None
        w=b[max(0,e-8000):e]
        j=w.rfind(b'\x29\x01\x1f')
        if j>=0 and w[j+3:].find(b'\0')==len(w)-j-4: src=w[j+3:-1].decode('latin1')
        else:
            j=w.rfind(b'\x29\x01\x34')
            if j>=0 and (len(w)-j-3)%2==0: src=w[j+3:-2].decode('utf-16le','replace')
        if src is not None: out.append(((m[2] or b'').decode('latin1'),m[1].decode(),src,'bp'))
    if re.search('Widget|WBP|_W\\.|Card|HUD|_DT|Lobby|Menu|_BP',f): raw=[m[1].decode() for m in re.finditer(rb'\x1f([\x20-\x7e]{3,})\0',b)]
    return f,out,raw,None
if __name__=='__main__':
    t=time.time()
    J=[(f,i) for f,i in X.files.items() if '/the_cabin_game/Content/' in f and f.endswith(('.uasset','.umap')) and (not SK.search(f) or KEEP.search(f.rsplit('/',1)[1]))]
    J=[a for a in J if X.ol[a[1]][1]<16e6]
    J.sort(key=lambda a:-X.ol[a[1]][1]); print(len(J),sum(X.ol[i][1] for _,i in J)/1e6,'MB',[(f.split('/')[-1],X.ol[i][1]//10**6) for f,i in J[:6]])
    T={};R={};err=[]
    with Pool(6) as p:
        for f,o,r,e in p.imap_unordered(job,J,4):
            if e: err.append((f,e))
            nm=f.split('/Content/')[-1]
            for ns,k,s,w in o: T.setdefault((ns,k,s),[]).append(nm+('#bp' if w=='bp' else ''))
            for s in r: R.setdefault(s,nm)
    E=[dict(ns=a,key=k,src=s,files=v) for (a,k,s),v in T.items()]
    json.dump(E,open('texts.json','w',encoding='utf8'),ensure_ascii=False,indent=1); json.dump(R,open('raw.json','w'),indent=1)
    U={e['src'] for e in E if e['src'].strip()}
    print('entries',len(E),'unique',len(U),'chars',sum(map(len,U)),'err',len(err),err[:3],collections.Counter(e['ns'] for e in E).most_common(4),'raw',len(R),round(time.time()-t))
    seen=set();c=None;o=open('list.txt','w',encoding='utf8')
    for e in sorted(E,key=lambda e:e['files'][0]):
        if e['src'] in seen or not e['src'].strip(): continue
        seen.add(e['src']); f=e['files'][0]
        if f!=c: o.write('## '+f.split('/')[-1]+'\n'); c=f
        o.write(repr(e['src'])+'\n')
