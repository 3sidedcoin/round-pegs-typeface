"""Complete the narrow set, ss10 (3.2): A B D G H K N P Q R S V Y Z and the figures, with their accented
forms, the narrow alternates of R B P (ss01 ss03 ss04 with ss10) and the abbreviation ligatures.

    python3 -I sources/tools/add_narrow.py          (writes build-narrow.json with the list of new glyphs)
    fontmake -u sources/RoundPegs-Regular.ufo -o ttf --conversion-error 0.5 --output-dir build-out
    python3 -I sources/tools/add_narrow_kern.py build-out/RoundPegs-Regular.ttf 3.103.ttf

Drawings are in sources/svg/narrow, 3 cells wide (Q 4).  It runs once, on a 3.103 UFO.  O and U stay 4 cells,
M and W 5.  An accent keeps its distance from the letter and is centred on the narrow width; a tail (ogonek,
cedilla) stays on the foot it hangs from.  N and Y replace the narrow forms from before 3.2.
"""
import json
import re
import importlib.util
import unicodedata as ud
from copy import deepcopy
from pathlib import Path

import ufoLib2
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.pointInsidePen import PointInsidePen

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("import_svg", HERE / "import_svg.py")
I = importlib.util.module_from_spec(_s)
_s.loader.exec_module(I)
src = HERE.parent / "RoundPegs-Regular.ufo"
u = ufoLib2.Font.open(src)
order = list(u.lib["public.glyphOrder"])
C = 128


def svg(name):
    return (HERE.parent / "svg/narrow" / f"{name}.svg").read_text()


def rowcells(g, y, w=8):
    out = ""
    for x in range(w):
        p = PointInsidePen(u, (x * C + 61, y * C + 57))
        g.draw(p)
        out += "#" if p.getResult() else "."
    return out


def new(name, after):
    if name in u:
        del u[name]
    g = u.newGlyph(name)
    if name not in order:
        order.insert(order.index(after) + 1, name)
    return g


FIG = "zero one two three four five six seven eight nine".split()
text = {n: svg(n) for n in "A B B.ss03 D H K P P.ss04 R R.ss01 S V Z Q G N Y".split()}
width = {n: 4 if n == "Q" else 3 for n in text}
for b, t in text.items():
    g = new(b + ".ss10", b)
    g.width = (width[b] + 1) * C
    I.draw(g, t, 24 if b == "Q" else I.FRAME)
for b in FIG:
    g = new(b + ".ss10", b)
    g.width = 4 * C
    I.draw(g, svg(b), I.FRAME)
g = new("one.ss02.ss10", "one.ss02")
g.width = 4 * C
for c in u["one.ss02.pnum"].contours:
    g.contours.append(deepcopy(c))


def feet(n):
    for y in (-1, 0):
        r = rowcells(u[n], y)
        if "#" in r:
            return r.index("#"), r.rindex("#") + 1


def ink(n):
    b = BoundsPen(u)
    u[n].draw(b)
    return b.bounds


sh={}
for b in text:
    (l,r),(L,R)=feet(b),feet(b+'.ss10');wr=round((ink(b)[2]-ink(b)[0])/C)
    sh[b]=dict(TOP=(width[b]-wr)*C//2,LEFT=(L-l)*C,RIGHT=(R-r)*C)
from fontTools.pens.areaPen import AreaPen
def sig(c):
    p=AreaPen();c.draw(p);b=c.getBounds();return (b.xMin,b.yMin,b.xMax,b.yMax,abs(p.value)/160)   # a few glyphs are stored the other way round
def ras(c):
    b=c.getBounds();o=set()
    for y in range(int(round(b.yMin/C)),int(round(b.yMax/C))):
        for x in range(int((b.xMax-b.xMin)//C+.5)):
            p=PointInsidePen(u,(round(b.xMin/64)*64+x*C+61,y*C+57));c.draw(p)
            if p.getResult():o.add((x,y))
    return o
def samec(c,d):   # same bounds and area: some accented letters carry their own copy with other points
    return all(abs(x-y)<=4 for x,y in zip(sig(c),sig(d))) and ras(c)==ras(d)
made={b:b for b in text}          # regular glyph -> base
problems=[]
for g in list(u):
    if not g.unicodes and not re.search(r'\.ss0[134]$',g.name):continue
    if g.name in text:continue
    root,_,ss=g.name.partition('.')
    if root not in u or not u[root].unicodes:continue
    d=ud.normalize('NFD',chr(u[root].unicodes[0]));b=d[0]+('.'+ss if ss else '')
    if b not in text or len(d)<2:continue
    marks=[c for c in g.contours]
    if not g.components:
        basec=list(u[b].contours);left=[]
        for c in marks:
            if not any(samec(c,q) for q in basec):left.append(c)
        if len(marks)-len(left)!=len(basec):
            problems.append((g.name,chr(u[root].unicodes[0]),len(marks),len(left)));continue
        marks=left
    n=new(g.name+'.ss10',g.name);n.width=(width[b]+1)*C
    p=n.getPen();p.addComponent(b+'.ss10',(1,0,0,1,0,0))
    areas=[]
    for c in marks:
        ap=AreaPen();c.draw(ap);areas.append(ap.value)
    flip=bool(marks) and max(areas,key=abs)>0
    for c in marks:
        ys=[q.y for q in c];top,bot=max(ys),min(ys)
        if bot>=5*C or top<=0:kind='TOP'           # floats above or below
        else:                                       # a tail joined to a foot
            kind='RIGHT' if ('\u0328' in d or root=='uni0136') else 'LEFT'
        cc=deepcopy(c)
        for q in cc:q.x+=sh[b][kind]
        if flip:cc.draw(I.ReverseContourPen(p))
        else:n.contours.append(cc)
    made[g.name]=b
print('drawn with their tail (svg/narrow):',problems)
# Ģ and Ș: the tail is part of the letter's outline, so trace letter and tail together
for name,base in (('uni0122','G'),('uni0218','S')):
    g=new(name+'.ss10',name);g.width=4*C;I.draw(g,svg(name),I.FRAME);made[name]=base
# --- abbreviation ligatures: every full regular capital in them becomes the narrow one
ligs=[]
full_caps={**{b:b+'.ss10' for b in text if '.' not in b},**{c:c+'.ss10' for c in 'CEL'}}
for g in [g for g in u if g.name.endswith('_period')]:
    cur=[deepcopy(c) for c in g.contours];w=g.width;hits=[]
    if g.name=='R_e_g_d_period':   # it still had the G from before 3.101 (square bottom left): give it the current one
        k=[c for c in cur if c.getBounds().xMin==10*C][0];cur=[c for c in cur if c is not k]
        q=deepcopy(u['G'].contours[0])
        for z in q:z.x+=10*C
        cur.append(q);g.contours[:]=[deepcopy(c) for c in cur]
    while True:
        found=None
        for cap,nar in full_caps.items():
            bc=list(u[cap].contours);x0=min(p.x for p in bc[0])
            for c in cur:
                dx=min(p.x for p in c)-x0
                match=[]
                for q in bc:
                    qq=deepcopy(q)
                    for p in qq:p.x+=dx
                    m=[k for k in cur if samec(k,qq)]
                    if not m:break
                    match.append(m[0])
                else:
                    found=(cap,nar,dx,match);break
            if found:break
        if not found:break
        cap,nar,dx,match=found;delta=u[nar].width-u[cap].width
        if cap=='S' and '_t' in g.name:delta=0   # the T is tucked over the regular S; the narrow S's top reaches further
        cur=[c for c in cur if not any(c is m for m in match)]
        for c in cur:
            if min(p.x for p in c)>=dx+u[cap].width-C:
                for p in c:p.x+=delta
        for q in u[nar].contours:
            qq=deepcopy(q)
            for p in qq:p.x+=dx
            qq_tag=qq;cur.append(qq)
        w+=delta;hits.append(cap)
    if hits:
        n=new(g.name+'.ss10',g.name);n.width=w
        for c in cur:n.contours.append(c)
        ligs.append(g.name)
u.lib['public.glyphOrder']=order
# --- features
fea=u.features.text
regs=sorted(made,key=order.index);newn={r:r+'.ss10' for r in regs}
# anchors
def anchors(m):
    n=m[1];
    if n in made:
        s=sh[made[n]];cls=m[4];k='LEFT' if cls=='LEFT' else 'RIGHT' if cls=='RIGHT' else 'TOP'
        return m[0]+'\n'+m[0].replace(f'base {n} <anchor {m[2]} ',f'base {n}.ss10 <anchor {int(m[2])+s[k]} ')
    return m[0]
digs={d:d+'.ss10' for d in FIG+['one.ss02']}
drop='|'.join(re.escape(x) for x in newn.values())
fea=re.sub(r'^ *pos base (?:%s) <anchor .*\n'%drop,'',fea,flags=re.M)
fea=re.sub(r'^ *pos base (\S+) <anchor (-?\d+) (-?\d+)> mark @(\w+);',anchors,fea,flags=re.M)
# substitutions
i=fea.index('feature ss10 {');j=fea.index('} ss10;',i);blk=fea[i:j]
have=set(re.findall(r'sub (\S+) by',blk))
blk+=''.join(f'  sub {r} by {newn[r]};\n' for r in regs if r not in have)
blk+=''.join(f'  sub {k} by {k.replace(".ss09","")}.ss10;\n' for k in order if k.endswith('.ss09'))   # ss09 + ss10: the one narrow K
fea=fea[:i]+blk+fea[j:]
i=fea.index('feature ss10 {',i+10);j=fea.index('} ss10;',i);blk=fea[i:j]
blk+=''.join(f'  sub {l} by {l}.ss10;\n' for l in ligs if f'sub {l} by' not in blk);fea=fea[:i]+blk+fea[j:]
i=fea.index('} ss10;')
fea=fea[:i]+''.join(f'  sub {a} by {b};\n' for a,b in {**digs,'zero.ss06':'zero.ss10','four.ss07':'four.ss10'}.items())+fea[i:]
# raised, lowered and fraction figures start from the narrow digits too
nine=FIG
fea=fea.replace('@FIG = [','@FIG_NARROW = ['+' '.join(digs[d] for d in nine)+'];\n@FIG = [',1)
for t in('SUP','INF'):
    a='onesuperior.ss02' if t=='SUP' else 'oneinferior.ss02'
    fea=fea.replace(f'  sub @FIG by @FIG_{t};\n',f'  sub @FIG by @FIG_{t};\n  sub @FIG_NARROW by @FIG_{t};\n  sub one.ss02.ss10 by {a};\n')
def ext(name,extra):
    global fea
    fea=re.sub(rf'^(@{name} = \[[^\]]*)\]',lambda m:m[1]+' '+extra+']',fea,count=1,flags=re.M)
ext('FIGALL',' '.join(digs[d] for d in nine)+' one.ss02.ss10')
ext('FIG_NUMR',' '.join(d+'.numr' for d in nine)+' one.ss02.numr')
ext('FIG_DNOM',' '.join(d+'inferior' for d in nine)+' oneinferior.ss02')
# abbreviations accept the narrow capital first
i=fea.index('lookup dlig_abbr {');j=fea.index('} dlig_abbr;');L=fea[i:j]
for c in 'BDPRSV':
    alts=[c]+[x for x in (c+'.ss10',) if x in u]
    L=re.sub(rf"(?<=[ ]){c}'",'['+' '.join(alts)+"]'",L)
fea=fea[:i]+L+fea[j:]
# letter classes: a narrow form wherever its regular form is listed
def cls(m):
    t=m[2].split();ex=[newn[x] for x in t if x in newn and newn[x] not in t]
    return m[1]+' '.join(t+ex)+']'
fea=re.sub(r'^(@(?:DL_PRE|LETTER) = \[)([^\]]*)\]',cls,fea,flags=re.M)
# old N and Y kerning goes: every rebuilt glyph is kerned again in one lookup (kern.py)
out=[]
for ln in fea.split('\n'):
    if re.match(r'\s*(enum )?pos (?!base|mark)|@K_',ln):
        ln2=re.sub(r'(?<=[\[ ])(?:%s)(?=[\] ])'%drop,'',ln);ln2=re.sub(r' +(?=\])','',ln2);ln2=re.sub(r'\[ +','[',ln2)
        if ln2!=ln:
            if '[]' in ln2 or re.match(r'\s*(enum )?pos +(\S+|\[[^\]]*\]) *-?\d+;',ln2) :continue
        ln=ln2
    out.append(ln)
fea='\n'.join(out)
fea = fea.replace('name "Narrow capitals"', 'name "Narrow caps & digits"')
u.features.text = fea
u.save()
json.dump({"made": {**made, **{d: d for d in digs}}}, open(HERE.parents[1] / "build-narrow.json", "w"))
print(len(made), "narrow letters,", len(digs), "figures,", len(ligs), "ligatures")
