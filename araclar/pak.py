import struct,sys,os
sys.path.append(os.path.abspath('dl/pyooz')); import ooz
P='C:/Program Files (x86)/Steam/steamapps/common/the cabin game/the_cabin_game/Content/Paks/the_cabin_game-Windows.pak'
D=open(P,'rb').read(); f=len(D)-221; assert D[f+17:f+21]==bytes.fromhex('e1126f5a')
io,isz=struct.unpack_from('<qq',D,f+25); X=D[io:io+isz]; p=0
def st(b,p):
    l,=struct.unpack_from('<i',b,p); p+=4
    return (b[p:p+l-1].decode('latin1'),p+l) if l>=0 else (b[p:p-2*l-2].decode('utf-16le'),p-2*l)
mount,p=st(X,0); n,seed=struct.unpack_from('<iQ',X,p); p+=12
if struct.unpack_from('<i',X,p)[0]: p+=4+16+20
else: p+=4
h,=struct.unpack_from('<i',X,p); p+=4; fo,fs_=struct.unpack_from('<qq',X,p); p+=16+20
es,=struct.unpack_from('<i',X,p); p+=4; ENC=X[p:p+es]
F=D[fo:fo+fs_]; q=0; nd,=struct.unpack_from('<i',F,0); q=4; files={}
for _ in range(nd):
    dn,q=st(F,q); nf,=struct.unpack_from('<i',F,q); q+=4
    for _ in range(nf):
        fn,q=st(F,q); files[(dn+fn).lstrip('/')],=struct.unpack_from('<i',F,q); q+=4
def read(name):
    p=files[name]; v,=struct.unpack_from('<I',ENC,p); p+=4
    if v&0x3f==0x3f: bsz,=struct.unpack_from('<I',ENC,p); p+=4
    else: bsz=(v&0x3f)<<11
    def g(bit):
        nonlocal p
        if v>>bit&1: r,=struct.unpack_from('<I',ENC,p); p+=4
        else: r,=struct.unpack_from('<q',ENC,p); p+=8
        return r
    off=g(31); us=g(30); m=v>>23&0x3f; cs=g(29) if m else us; nb=v>>6&0xffff; assert not v>>22&1
    hdr=53+(4+16*nb if m else 0)
    if not m: return D[off+hdr:off+hdr+us]
    if nb==1: sz=[cs]; bsz=us
    else: sz=struct.unpack_from('<%dI'%nb,ENC,p)
    o=off+hdr; out=b''
    for s in sz:
        w=min(bsz,us-len(out)); r=D[o:o+s]; out+=r[:w] if s==w else ooz.decompress(r,w); o+=s
    return out
if __name__=='__main__':
    from fontTools.ttLib import TTFont
    import io as I
    print(mount,n,len(files)); os.makedirs('fonts',exist_ok=True)
    for k in files:
        if k.endswith('.ufont'):
            b=read(k); fn=k.split('/')[-1]; open('fonts/'+fn,'wb').write(b)
            try:
                t=TTFont(I.BytesIO(b)); c=t.getBestCmap(); os2=t['OS/2']
                print(k,len(b),t.sfntVersion.encode(),'glyf' in t,'fsType',os2.fsType,'EKSIK:',''.join(x for x in 'çÇğĞıİöÖşŞüÜâ' if ord(x) not in c),'var:',''.join(x for x in '¨˘¸˙' if ord(x) in c),repr(t['name'].getDebugName(13))[:90])
            except Exception as e: print(k,b[:8],repr(e))
