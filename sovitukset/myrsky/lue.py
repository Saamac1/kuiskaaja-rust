# Humdrum **kern (pianosonaatti, kaksi viivastoa) -> nuotit.json.   python3 lue.py KERN-KANSIO nuotit.json
import sys,re,json
from fractions import Fraction as F
S=dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11); out={}
def savel(s):
    m=re.search(r'([a-gA-G])\1*',s); L=m[0]; p=S[L[0].lower()]+(60+12*(len(L)-1) if L[0].islower() else 48-12*(len(L)-1))
    return p+s.count('#')-s.count('-')
def lue(f):
    R=[l.rstrip('\n').split('\t') for l in open(f) if l.strip() and not l.startswith('!!')]
    sp=[]; t=F(0); N=[]; D=[]; TE=[]; BAR=[]; PED=[]; LAB=[]; EXP=None; auki={}; ek=0
    for r in R:
        if r[0].startswith('**'): sp=[[c,i,F(0)] for i,c in enumerate(r)]; continue      # tyyppi, alkup. sarake, loppuhetki
        if r[0].startswith('!'): continue
        if r[0][0] in '*=': t=max([t]+[min((q[2] for q in sp if q[0]=='**kern'),default=t)])   # tahtiviiva ja tempo edellisen sävelen loppuun
        if r[0].startswith('*'):
            for (c,i,_),x in zip(sp,r):
                if x.startswith('*MM') and i==0 and x[3:4].isdigit(): TE.append((t,float(x[3:])))
                if x=='*ped': PED.append((t,1))
                if x=='*Xped': PED.append((t,0))
                if i==0 and x.startswith('*>'):
                    if '[' in x:
                        if 'norep' in x: EXP=x[x.index('[')+1:-1].split(',')
                    else: LAB.append((t,x[2:]))
            n=[]; j=0
            while j<len(r):
                x=r[j]; q=sp[j]
                if x=='*^': n+=[q[:],q[:]]
                elif x=='*v':
                    k=j
                    while k+1<len(r) and r[k+1]=='*v' and sp[k+1][1]==q[1]: k+=1
                    n.append([q[0],q[1],max(z[2] for z in sp[j:k+1])]); j=k
                elif x=='*-': pass
                elif x=='*x' and j+1<len(r) and r[j+1]=='*x': n+=[sp[j+1],q]; j+=1
                else: n.append(q)
                j+=1
            sp=n; continue
        if r[0].startswith('='):
            m=re.match(r'=+(\d+)',r[0]); BAR.append((t,int(m[1]) if m else -1)); continue
        ks=[q for q in sp if q[0]=='**kern']; ta=[x for q,x in zip(sp,r) if q[0]=='**kern' and x!='.']
        koru=bool(ta) and all('q' in x.lower() for x in ta)
        u=min((q[2] for q in ks),default=t)
        if u>t: t=u                                            # koru soi ennen tätä hetkeä
        vn={}
        for q,x in zip(sp,r):
            if q[0]=='**dynam':
                if x!='.': D.append((t,x))
                continue
            if q[0]!='**kern': continue
            v=vn.get(q[1],0); vn[q[1]]=v+1
            if x=='.': continue
            du=None
            for y in x.split(' '):
                g='q' in y.lower(); m=re.search(r'(\d+)(?:%(\d+))?(\.*)',y); d=F(0)
                if m and not g:
                    d=F(4)*F(int(m[2] or 1),int(m[1])) if int(m[1]) else F(8); d=d*(2-F(1,2**len(m[3])))
                du=d if du is None else du
                if 'r' in y and not re.search('[a-gA-G]',y): continue
                a=[z for z,c in(('stacc',"'"),('stacciss','`'),('accent','^'),('tenuto','~'),('ferm',';'),('trill','T'),('trill1','t'),('mord','M'),('mord1','m'),('turn','S'),('turn1','$'),('sf','z'),('arp',':'),('(','('),(')',')')) if c in y]
                yl='yy' in y; p=savel(y); st=1 if q[1]==1 else 0
                if ('_' in y or ']' in y) and (st,p) in auki:
                    n=auki[(st,p)]; n[1]+=d
                    if ']' in y: del auki[(st,p)]
                    continue
                n=[t,d,p,a,st,v,g,ek]; ek+=1; N.append(n)
                if '[' in y: auki[(st,p)]=n
            if du and not koru: q[2]=t+du
    end=max(q[2] for q in sp) if sp else max(n[0]+n[1] for n in N)
    end=max(end,max(n[0]+n[1] for n in N))
    # esitysjärjestys ilman kertauksia
    LAB=LAB or [(F(0),'A')]; seg={}
    for i,(a,l) in enumerate(LAB): seg[l]=(a,LAB[i+1][0] if i+1<len(LAB) else end)
    o=F(0); r=dict(N=[],D=[],tempo=[],bar=[],ped=[],osat=[])
    for l in EXP or [l for _,l in LAB]:
        a,b=seg[l]; s=lambda x:float(x-a+o)
        r['osat'].append((l,float(o),float(a)))
        r['N']+=[[s(n[0]),float(n[1])]+n[2:7] for n in N if a<=n[0]<b]
        r['D']+=[(s(x),y) for x,y in D if a<=x<b]
        ed=[v for x,v in TE if x<=a]; r['tempo']+=[(float(o),ed[-1] if ed else 100.)]+[(s(x),y) for x,y in TE if a<x<b]
        r['bar']+=[(s(x),y) for x,y in BAR if a<=x<b]; r['ped']+=[(s(x),y) for x,y in PED if a<=x<b]; o+=b-a
    r['loppu']=float(o); return r
for i in(1,2,3):
    out[str(i)]=r=lue(f'{sys.argv[1]}/sonata17-{i}.krn'); c={}
    for n in r['N']:
        for a in n[3]: c[a]=c.get(a,0)+1
    v=[y-x for (x,_),(y,_) in zip(r['bar'],r['bar'][1:])]
    print(i,len(r['N']),'nuottia',r['loppu'],'iskua, tahteja',max(b for _,b in r['bar']),'poikkeavat pituudet',[(b[1],round(d,3)) for b,d in zip(r['bar'],v) if abs(d-sorted(v)[len(v)//2])>.01][:20],r['osat'],min(n[2] for n in r['N']),max(n[2] for n in r['N']),c,'etuh',sum(n[6] for n in r['N']),'tempot',[(round(a),b) for a,b in r['tempo']][:50])
json.dump(out,open(sys.argv[2],'w'))
