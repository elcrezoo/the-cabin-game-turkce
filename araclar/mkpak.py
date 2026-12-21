import struct,hashlib,pak,os
G=[k for k in pak.files if k.endswith('.ufont') and 'Engine/' not in k and 'veteran' not in k]
def fs(s): b=s.encode()+b'\0'; return struct.pack('<i',len(b))+b
def rec(off,b): return struct.pack('<qqqI',off,len(b),len(b),0)+hashlib.sha1(b).digest()+b'\0'+struct.pack('<I',0)
out=b''; idx=fs('../../../')+struct.pack('<i',len(G))
for k in G:
    b=open('yeni/'+k.split('/')[-1],'rb').read(); idx+=fs(k)+rec(len(out),b); out+=rec(0,b)+b
foot=bytes(16)+b'\0'+struct.pack('<IIqq',0x5A6F12E1,8,len(out),len(idx))+hashlib.sha1(idx).digest()+bytes(160)
assert len(foot)==221
open('zz_turkce_P.pak','wb').write(out+idx+foot); print(len(G),len(out+idx+foot),G)
