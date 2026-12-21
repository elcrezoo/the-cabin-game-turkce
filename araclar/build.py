import json,struct,zlib,re,collections
E=json.load(open('texts.json',encoding='utf8')); N=lambda s:s.replace('\r\n','\n')
S={e['src'] for e in E}; tr={}; bad=[]
for fn in ('ceviri1.txt','ceviri2.txt'):
    for l in open(fn,encoding='utf8'):
        l=l.rstrip('\n')
        if not l: continue
        a,b=l.split(' => ',1); a=a.strip().replace('\\n','\n'); b=b.replace('\\n','\n')
        if a.endswith('*'): h=[s for s in S if N(s).strip().startswith(a[:-1])]
        else: h=[s for s in S if N(s).strip()==a]
        if not h or (a.endswith('*') and len({s.strip() for s in h})>1): bad.append((a[:60],len(h)))
        for s in h:
            lead=s[:len(s)-len(s.lstrip())]; tail=s[len(s.rstrip()):]
            tr[s]=lead+(b.replace('\n','\r\n') if '\r\n' in s else b).strip()+tail
# internal state enums are never shown; leave untouched
INT=re.compile(r'(State|Status|Anim\w*|AnimType|Enum_\w+|WallType|WindowType|CloverCardType|KnightStatueType|EBeamMesh|StalkerEnum|LadderState)\.uasset$')
ent=[]; left=collections.OrderedDict()
for e in E:
    s=e['src']
    if all(INT.search(f) for f in e['files']) and not any('FogMachine' in f for f in e['files']): continue
    if s in tr: ent.append((e['key'],s,tr[s]))
    elif re.search('[A-Za-z]{2}',s): left[s]=e['files'][0].split('/')[-1]
ph=[s for s in tr if re.findall(r'\{.*?\}',s)!=re.findall(r'\{.*?\}',tr[s])]
def fs(s):
    if s=='': return struct.pack('<i',0)
    try: b=s.encode('ascii')+b'\0'; return struct.pack('<i',len(b))+b
    except UnicodeEncodeError: b=s.encode('utf-16le')+b'\0\0'; return struct.pack('<i',-(len(b)//2))+b
strs=list(dict.fromkeys(t for *_,t in ent)); ix={t:i for i,t in enumerate(strs)}
seen={}; dup=[k for k,s,t in ent if seen.setdefault(k,s)!=s]
body=struct.pack('<I',1)+fs('')+struct.pack('<I',len(ent))+b''.join(fs(k)+struct.pack('<Ii',zlib.crc32(s.encode('utf-32-le')),ix[t]) for k,s,t in ent)
head=bytes.fromhex('0E147475674A03FC4A15909DC3377F1B')+b'\x01'
off=len(head)+8+len(body)
open('Game.locres','wb').write(head+struct.pack('<q',off)+body+struct.pack('<I',len(strs))+b''.join(map(fs,strs)))
print('girdi',len(ent),'metin',len(strs),'boyut',off,'HATALI',bad,'yer tutucu',ph,'cakisan',dup); print('CEVRILMEYEN',list(left.items()))
