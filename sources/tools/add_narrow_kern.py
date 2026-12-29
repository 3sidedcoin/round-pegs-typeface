"""Kerning for the narrow set (3.2), one lookup at the end of features.fea.  A narrow form keeps the kerning of its
regular form, less any pair that would then sit closer than the regular pair does.  Where two marks as wide as 4
cells (breve, tilde), or a tail and a mark below, would meet only because the letters are narrow, the pair opens by
1 cell.

    python3 -I sources/tools/add_narrow_kern.py NEW.ttf REGULAR.ttf     (run after add_narrow.py; needs freetype-py numpy)
"""
import sys,json,re,freetype,numpy as np
from collections import defaultdict
from pathlib import Path
from fontTools.ttLib import TTFont
ROOT=Path(__file__).resolve().parents[2]
NEW,BASE=sys.argv[1:3];made=json.load(open(ROOT/'build-narrow.json'))['made']
def pairs(f):
    """sum of every plain pair adjustment (GPOS 2) in the kern feature"""
    G=f['GPOS'].table;ix=[i for r in G.FeatureList.FeatureRecord if r.FeatureTag=='kern' for i in r.Feature.LookupListIndex]
    L=[]
    for i in sorted(set(ix)):
        lk=G.LookupList.Lookup[i];subs=[getattr(s,'ExtSubTable',s) for s in lk.SubTable]
        if subs[0].LookupType==2:L.append([(s,{g:n for n,g in enumerate(s.Coverage.glyphs)}) for s in subs])
    pf={}
    def k(a,b):
        t=0
        for subs in L:
            for s,cov in subs:
                if a not in cov:continue
                if s.Format==1:
                    d=pf.get(id(s))
                    if d is None:d=pf[id(s)]={(g,r.SecondGlyph):(r.Value1.XAdvance if r.Value1 and hasattr(r.Value1,'XAdvance') else 0) for g,ps in zip(s.Coverage.glyphs,s.PairSet) for r in ps.PairValueRecord}
                    if (a,b) in d:t+=d[a,b];break
                else:
                    v=s.Class1Record[s.ClassDef1.classDefs.get(a,0)].Class2Record[s.ClassDef2.classDefs.get(b,0)].Value1
                    t+=getattr(v,'XAdvance',0) if v else 0;break
        return t
    return k
def shapes(path):
    f=TTFont(path);ft=freetype.Face(str(path));ft.set_pixel_sizes(0,64);E={};o=f.getGlyphOrder();up=11;dn=4;R=(up+dn)*8
    for i,n in enumerate(o):
        ft.load_glyph(i,freetype.FT_LOAD_RENDER|freetype.FT_LOAD_NO_HINTING);b=ft.glyph.bitmap
        l=np.full(R,1e6);r=np.full(R,-1e6)
        if b.width and b.rows:
            a=np.array(b.buffer,np.uint8).reshape(b.rows,b.pitch)[:,:b.width]>127
            for j in range(b.rows):
                w=np.flatnonzero(a[j]);y=ft.glyph.bitmap_top-j-1+dn*8
                if len(w) and 0<=y<R:l[y]=w[0]+ft.glyph.bitmap_left;r[y]=w[-1]+1+ft.glyph.bitmap_left
        R2=r.copy()                       # 2 px up and down, so cells that meet at a corner count as touching
        for s in(1,2):R2[s:]=np.maximum(R2[s:],r[:-s]);R2[:-s]=np.maximum(R2[:-s],r[s:])
        E[n]=(l,R2,f['hmtx'][n][0]/16)
    return f,E
f0,E0=shapes(BASE);f1,E1=shapes(NEW);k0=pairs(f0);kn=pairs(f1)
def gaps(E,a,names):
    M=np.stack([E[n][0] for n in names]);return (np.min(M-E[a][1],axis=1)+E[a][2])/8
new={v+'.ss10':v for v in made};new.update({'one.ss10':'one.pnum','one.ss02.ss10':'one.ss02.pnum'})   # the regular 1 is spaced for columns; its proportional form is the like-for-like one
reg=lambda n:new.get(n,n)
allg=[g for g in f1.getGlyphOrder() if g in E1 and (g in new or g in E0) and not g.startswith('.') and E1[g][2]>0 and '_period' not in g]
base=[reg(g) for g in allg]
K={};loose=[];wide=[]
def upper(n):return min(E1[n][0][(4+6)*8:(4+8)*8])<0 or max(E1[n][1][(4+6)*8:(4+8)*8])>E1[n][2]-8
over={n for n in allg if n.endswith('.ss10') and E1[n][2]<=32 and min(E1[n][0][80:96])<0 and max(E1[n][1][80:96])>E1[n][2]-8}   # marks that hang over both sides
print('overhanging marks on 3-cell letters:',len(over),sorted(over))
for a in allg:
    ra=reg(a);n_g=gaps(E1,a,allg);r_g=gaps(E0,ra,base)
    for i,b in enumerate(allg):
        isnew=a in new or b in new
        if not isnew and not(a in over and b in over or a in over or b in over):continue
        inh=k0(ra,base[i]) if isnew else kn(a,b)
        # an old narrow letter carries its own kerning: prefer it over nothing
        k=inh
        if k<0:
            want=min(1,r_g[i]+inh/128)
            while k<0 and n_g[i]+k/128<want-.13:k=min(0,k+128)
            if k!=inh:loose.append((a,b,inh,k))
        if (a in over or b in over) and n_g[i]+k/128<.13 and n_g[i]+k/128>-1:
            # only where it is the marks above that meet
            top=(np.min((E1[b][0]-E1[a][1])[80:])+E1[a][2])/8+k/128
            if top<.13:k+=128;wide.append((a,b))
        if isnew and n_g[i]+k/128<.13 and r_g[i]+inh/128>=.13:k+=128;wide.append((a,b))   # tails and marks below that only meet when narrow
        if not isnew:k-=inh
        if k:K[a,b]=int(k)
print(len(K),'pairs;',len(loose),'loosened;',len(wide),'widened for marks')
s=defaultdict(set)
for a,b,i,k in loose:s[a.split('.')[0],i,k].add(b)
for q,v in sorted(s.items()):
    if len(q[0])==1:print('  loosened',q,sorted(v)[:14],len(v))
byA=defaultdict(dict)
for (a,b),k in K.items():byA[a][b]=k
grp=defaultdict(list)
for a,d in byA.items():grp[tuple(sorted(d.items()))].append(a)
t='\n# --- narrow set (generated by sources/tools/add_narrow_kern.py) ---\nfeature kern {\n  lookup ss10_kern {\n    lookupflag 0;\n'
for d,al in grp.items():
    v=defaultdict(list)
    for b,k in d:v[k].append(b)
    for k,bl in sorted(v.items()):t+=f"    enum pos [{' '.join(al)}] [{' '.join(bl)}] {k};\n"
t+='  } ss10_kern;\n} kern;\n'
p=ROOT/'sources/RoundPegs-Regular.ufo/features.fea';s=p.read_text().split('\n# --- narrow set')[0];p.write_text(s+t)
