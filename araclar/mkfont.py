import glob,os,math
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen,RecordingPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.cu2quPen import Cu2QuPen
os.makedirs('yeni',exist_ok=True)
BASE={'ç':'c','Ç':'C','ğ':'g','Ğ':'G','ı':'i','İ':'I','ö':'o','Ö':'O','ş':'s','Ş':'S','ü':'u','Ü':'U','â':'a','Â':'A'}
def split(v):
    out=[];c=[]
    for o in v:
        c.append(o)
        if o[0] in('closePath','endPath'): out.append(c); c=[]
    return out
def bnd(cs):
    p=BoundsPen(None)
    for c in cs: rp=RecordingPen(); rp.value=c; rp.replay(p)
    return p.bounds
for f in sorted(glob.glob('fonts/*.ufont')):
    n=os.path.basename(f)
    if n.startswith(('Roboto','Droid','veteran')): continue
    t=TTFont(f); gs=t.getGlyphSet(); cm=t.getBestCmap()
    def get(ch):
        g=cm.get(ord(ch))
        if not g: return []
        r=DecomposingRecordingPen(gs); gs[g].draw(r); return split(r.value)
    def xf(cs,sx,sy,dx,dy):
        r=RecordingPen(); tp=TransformPen(r,(sx,0,0,sy,dx,dy))
        for c in cs: q=RecordingPen(); q.value=c; q.replay(tp)
        return split(r.value)
    H=bnd(get('H')); h=H[3]-H[1]; dot=get('.'); db=bnd(dot); com=get(','); cb=bnd(com)
    d=min(max(db[2]-db[0],db[3]-db[1]),.17*h); sc=d/max(db[2]-db[0],db[3]-db[1]); gap=.45*d
    xh=bnd(get('x'))[3]
    def putdot(cx,y): return xf(dot,sc,sc,cx-sc*(db[0]+db[2])/2,y-sc*db[1])
    def breve(cx,y,w,inv=False):
        tk=max(.45*d,.035*h); N=14; pts=[]
        R=w/2; D=.62*w if not inv else .5*w
        out_=[(-R*math.cos(math.pi*i/N),-D*math.sin(math.pi*i/N)) for i in range(N+1)]
        inn=[(-(R-tk*.6)*math.cos(math.pi*i/N),-(D-tk)*math.sin(math.pi*i/N)) for i in range(N,-1,-1)]
        pts=[(cx+a,y+D+b) for a,b in out_+inn]
        if inv: pts=[(cx+a,y-b) for a,b in out_+inn]
        P=[('moveTo',(pts[0],))]+[('lineTo',(p,)) for p in pts[1:]]+[('closePath',())]
        return [P]
    ic=get('i'); body=[c for c in ic if bnd([c])[1]<.8*xh]
    dotted=len(body)<len(ic)
    if n.startswith('Carnevalee'): dotted=False; body=ic
    dotless=body
    todo=[]
    for ch,b in BASE.items():
        if get(ch): continue
        if ch=='ı': todo.append((ch,dotless,b)); continue
        cs=get(b); B=bnd(cs); cx=(B[0]+B[2])/2; w=B[2]-B[0]
        # letters like g/a are centred on their bowl, ignore swashes
        top=B[3]+gap; m=[]
        if ch in 'çÇşŞ': s=min(1.1*sc,.3*h/(cb[3]-cb[1])); m=xf(com,s,s,cx-s*(cb[0]+cb[2])/2,min(B[1],0)-.25*d-s*cb[3])
        elif ch in 'öÖüÜ': g=min(max(.27*w,.62*d),1.3*d); m=putdot(cx-g,top)+putdot(cx+g,top)
        elif ch=='İ': m=putdot(cx,top)
        elif ch in 'ğĞ': m=breve(cx,top,min(max(.55*w,2.2*d),.42*h))
        else: m=breve(cx,top,min(.5*w,.35*h),True)
        todo.append((ch,cs+m,b))
    if not dotted:
        B=bnd(ic); todo.append(('i',ic+putdot((B[0]+B[2])/2,B[3]+gap),'i'))
    cff='CFF ' in t
    names={}
    if not cff: t['glyf']; order=t.getGlyphOrder()
    for ch,cs,b in todo:
        nm='tr%04X'%ord(ch); bw=t['hmtx'][cm[ord(b)]][0]; bb=bnd(cs)
        r=RecordingPen(); [setattr(r,'value',r.value+c) for c in cs]
        if cff:
            top_=t['CFF '].cff.topDictIndex[0]; C=top_.CharStrings; pv=C[cm[ord(b)]].private
            p=T2CharStringPen(bw-pv.nominalWidthX,None); r.replay(p); s=p.getCharString(pv,top_.GlobalSubrs)
            C.charStringsIndex.append(s); C.charStrings[nm]=len(C.charStringsIndex)-1; top_.charset.append(nm)
        else:
            p=TTGlyphPen(None); r.replay(Cu2QuPen(p,1,reverse_direction=False)); t['glyf'][nm]=p.glyph()
        t['hmtx'][nm]=(bw,int(round(bb[0]))); names[ord(ch)]=nm
    if cff: t.setGlyphOrder(t['CFF '].cff.topDictIndex[0].charset)
    for s in t['cmap'].tables:
        if s.isUnicode(): s.cmap.update(names)
    for x in ('hdmx','LTSH','VDMX','DSIG'):
        if x in t: del t[x]
    if t['post'].formatType==2.0: t['post'].extraNames=[];t['post'].mapping={}
    hh=t['hhea']; print(n,'eklenen',''.join(c for c,*_ in todo),'noktali i:',dotted,'asc',hh.ascent,'H',H[3])
    t.save('yeni/'+n)
