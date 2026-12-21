import struct,re,json,ctypes,collections
R='C:/Program Files (x86)/Steam/steamapps/common/the cabin game/the_cabin_game/Content/Paks/the_cabin_game-Windows'
import sys,os
sys.path.append(os.path.abspath('dl/pyooz'))
import ooz
def dec(b,n):
    r=ooz.decompress(b,n)
    if len(r)!=n: raise Exception('len')
    return r
d=open(R+'.utoc','rb').read()
hs,n,nb,bs,mc,ml,cbs,dis,pc=struct.unpack_from('<9I',d,20)
seeds,=struct.unpack_from('<I',d,84); noph,=struct.unpack_from('<I',d,96)
p=hs; ids=[d[p+12*i:p+12*i+12] for i in range(n)]; p+=12*n
ol=[(int.from_bytes(d[p+10*i:p+10*i+5],'big'),int.from_bytes(d[p+10*i+5:p+10*i+10],'big')) for i in range(n)]; p+=10*n
p+=4*seeds+4*noph; bp=p; p+=12*nb+mc*ml
# directory index
q=p
def u():
    global q; v,=struct.unpack_from('<I',d,q); q+=4; return v
def s():
    global q; l,=struct.unpack_from('<i',d,q); q+=4
    if l<0: r=d[q:q-2*l].decode('utf-16le'); q-=2*l
    else: r=d[q:q+l].decode('latin1'); q+=l
    return r.rstrip('\0')
mount=s(); D=[(u(),u(),u(),u()) for _ in range(u())]; F=[(u(),u(),u()) for _ in range(u())]; S=[s() for _ in range(u())]
N=0xffffffff; files={}
st=[(0,mount)]
while st:
    i,path=st.pop(); nm,ch,sib,f=D[i]
    if nm!=N: path=path+S[nm]+'/'
    while f!=N: files[path+S[F[f][0]]]=F[f][2]; f=F[f][1]
    while ch!=N: st.append((ch,path)); ch=D[ch][2]
fh=open(R+'.ucas','rb')
def read(i):
    o,l=ol[i]; out=b''
    for b in range(o//cbs,(o+l+cbs-1)//cbs):
        e=d[bp+12*b:bp+12*b+12]; off=int.from_bytes(e[:5],'little'); c=int.from_bytes(e[5:8],'little'); un=int.from_bytes(e[8:11],'little')
        fh.seek(off); x=fh.read((c+15)&~15)[:c]; out+=dec(x,un) if e[11] else x
    return out[o%cbs:][:l]
if __name__=='__main__':
    print(mount,len(files)); T={}; raw={}; err=0
    def fs(b,p):
        l,=struct.unpack_from('<i',b,p); p+=4
        if l==0: return '',p
        if 0<l<20000 and p+l<=len(b) and b[p+l-1]==0: return b[p:p+l-1].decode('latin1'),p+l
        if -20000<l<0 and p-2*l<=len(b): return b[p:p-2*l-2].decode('utf-16le'),p-2*l
        raise ValueError
    key=re.compile(rb'\x21\0\0\0[0-9A-F]{32}\0')
    st_=rb'(?:\x1f([^\0]*)\0|\x34((?:(?!\0\0)..)*)\0\0)'
    bc=re.compile(rb'\x29\x01'+st_*3,re.S)
    g=lambda a,b:(a.decode('latin1') if a is not None else b.decode('utf-16le'))
    for f,i in files.items():
        if 'the_cabin_game/' not in f or not f.endswith(('.uasset','.umap')): continue
        try: b=read(i)
        except Exception as e: err+=1; print(f,e); continue
        nm=f.split('/Content/')[-1]
        for m in key.finditer(b):
            k=m.group()[4:-1].decode()
            try: src,_=fs(b,m.end())
            except Exception: continue
            ns=None
            for L_ in range(0,80):   # namespace FString directly precedes the key
                a=m.start()-4-L_
                if a<5: break
                l,=struct.unpack_from('<i',b,a)
                if l==L_ and b[a-1]==0 and (l==0 or b[m.start()-1]==0): ns=b[a+4:m.start()].rstrip(b'\0').decode('latin1'); break
            T.setdefault((ns,k,src),[]).append(nm)
        for m in bc.finditer(b):
            x=m.groups(); src,k,ns=g(*x[:2]),g(*x[2:4]),g(*x[4:6]); T.setdefault((ns,k,src),[]).append(nm+'#bp')
        if re.search('Widget|WBP|_W\\.|Card|HUD|_DT|Lobby|Menu',nm):
            for m in re.finditer(rb'\x1f([\x20-\x7e]{4,})\0',b): raw.setdefault(m[1].decode(),nm)
    E=[dict(ns=a,key=k,src=s,files=v) for (a,k,s),v in T.items()]
    json.dump(E,open('texts.json','w',encoding='utf8'),ensure_ascii=False,indent=1); json.dump(raw,open('raw.json','w'),indent=1)
    U=collections.OrderedDict((e['src'],e['files'][0]) for e in E if e['src'].strip())
    print('entries',len(E),'unique',len(U),'chars',sum(map(len,U)),'err',err,'ns',collections.Counter(e['ns'] for e in E).most_common(5),'raw',len(raw))
