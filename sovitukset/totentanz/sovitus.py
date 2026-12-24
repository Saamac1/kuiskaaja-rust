# Liszt: Totentanz S.126 luurankokuorolle ja midisidiousin fantasy-pankille.  python3 sovitus.py nuotit.json   (nuotit.json tulee lue.py:stä)
# Soittimet soittavat partituurin nuotit; kuoro laulaa Dies irae -sekvenssin säkeitä siellä, missä teema kulkee orkesterissa.
# Toinen versio: python3 sovitus.py nuotit.json chiptune [nopeus, oletus 1.25]  (chiptune-pankki, tarkoitettu ruututilaan 50 Hz ja ilman kaikua).
# Soittimia on enemmän kuin MIDI-kanavia, joten piano ja lyömäsoittimet menevät eri tiedostoon kuin orkesteri.
import sys,json,re,bisect
from apu import Yhtye,kuoro
J=json.load(open(sys.argv[1])); N=J['N']; X=J['X']; ALKU=2.6; CHIP='chiptune' in sys.argv[2:]; NOPEUS=float(sys.argv[3]) if len(sys.argv)>3 else 1.25 if CHIP else 1
NUM=dict(rebec=41,fiideli=42,gamba=43,bassogamba=44,psalttari=46,harppu=47,luut=14,cembalo=7,dulcimer=1,teorbi=33,traverso=74,luuhuilu=78,skalmeija=69,
 krumm=72,dulciaani=71,busine=57,sackbut=58,lasi=11,malja=12,tiuut=113,kello=15,nakkarat=48,sota=117,nahka=118)
MIT={41:-30.9,42:-31.1,43:-31.9,44:-33.5,46:-41.6,47:-36.3,14:-38.3,7:-31.1,1:-28.1,33:-30.3,74:-26.1,78:-26.1,69:-30,72:-26.4,71:-28.6,57:-24.7,58:-26.5,11:-32.9,12:-29.5}
#         soitin       taso dB  paikka
PAIKAT=dict(picc=('luuhuilu',-35.5,88),fl=('traverso',-32.5,80),ob=('skalmeija',-33.5,72),cl=('krumm',-33.5,54),fg=('dulciaani',-31.5,60),cor=('sackbut',-31,38),tr=('busine',-31,76),
 tb1=('sackbut',-31,84),tb2=('sackbut',-31,84),tuba=('dulciaani',-30.5,70),v1=('rebec',-29.5,36),v2=('fiideli',-30.5,50),va=('gamba',-31,78),vc=('bassogamba',-30,90),cb=('bassogamba',-30,64))
if CHIP:                                                   # samat paikat, C64:n ja NESin äänet: numero ja mitattu taso (ruututila, ei kaikua)
    for k,g,x in (('rebec',41,-34.3),('fiideli',42,-34.6),('gamba',43,-33.7),('bassogamba',44,-34.9),('luut',14,-40.1),('harppu',108,-32),('teorbi',34,-27.8),('traverso',74,-27.9),
     ('luuhuilu',73,-27.8),('skalmeija',69,-31.5),('krumm',72,-28.1),('dulciaani',71,-31.4),('busine',57,-27.6),('sackbut',58,-28.1),('torvi',61,-28.6),('kolmio',40,-32.4),
     ('pulssi',1,-28.4),('kantti',81,-27.4),('sid',39,-23.1),('clavi',8,-36.4),('arp',91,-31),('rasia',11,-39.5),('vibra',12,-30.6),('nakkarat',48,-46.3)): NUM[k]=g; MIT[g]=x
    PAIKAT.update(cor=('torvi',-31,38),tuba=('kolmio',-31,70)); PAIKAT={k:(w,d-3,p) for k,(w,d,p) in PAIKAT.items()}
# ---------------------------------------------------------------- aika
Q=[(a,q*NOPEUS) for a,q in J['tempo']]; T0=[ALKU]
for (a,q),(b,_) in zip(Q,Q[1:]): T0.append(T0[-1]+(b-a)*60/q)
QA=[a for a,_ in Q]
def T(t): i=max(0,bisect.bisect_right(QA,t+1e-9)-1); return T0[i]+(t-QA[i])*60/Q[i][1]
LOPPU=J['bar'][-1][0]+J['bar'][-1][2]
# ---------------------------------------------------------------- voimakkuus: merkit ja kiilat stemmoittain
V=dict(pppp=.34,ppp=.38,pp=.45,p=.55,mp=.65,mf=.75,f=.87,ff=1,fff=1.1,ffff=1.15)
def dyn(k):
    P=[(0.,.8)]; auki=None
    for t,a,x in sorted((q for q in X[k] if q[1] in 'DW'),key=lambda q:q[0]):
        if a=='D' and x in V:
            if auki and auki[2] is None: P.append((t-.01,V[x]))              # kiila päättyy tähän merkkiin
            elif auki: P[-1]=(auki[2],V[x]) if t-auki[2]<2 else P[-1]
            P.append((t,V[x])); auki=None
        elif a=='W':
            if x in('crescendo','diminuendo'): P.append((t,P[-1][1])); auki=[t,x,None]
            elif auki: P.append((t,max(.4,min(1.1,P[-1][1]*(1.22 if auki[1]=='crescendo' else .8))))); auki[2]=t
    P.sort(key=lambda p:p[0]); A=[p[0] for p in P]
    def f(t):
        i=bisect.bisect_right(A,t+.02)-1
        if i+1>=len(P): return P[i][1]
        (a,x),(b,y)=P[i],P[i+1]; return x if b-a<.02 else x+(y-x)*(t-a)/(b-a) if (a,x) in KII.get(k,()) or b-t<.02 else x
    KII[k]={P[i] for i in range(len(P)-1) if any(q[1]=='W' and q[2] in('crescendo','diminuendo') and abs(q[0]-P[i][0])<.01 for q in X[k])}
    return f
KII={}
def tapa(k):                                               # pizz. / arco / col legno
    L=[(0,'arco')]+[(t,'pizz' if 'pizz' in x.lower() else 'legno' if 'legno' in x.lower() else 'arco') for t,a,x in X[k] if a=='T' and re.search('pizz|arco|legno',x.lower())]
    return lambda t:L[bisect.bisect_right([a for a,_ in L],t+.6)-1][1]
O=[]; S=[]; TAIV=[]                                        # (soitin@paikka, alku, kesto, sävel, voima): orkesteri ja solisti
def paino(a): return 1.18 if 'strong-accent' in a else 1.12 if 'accent' in a or 'staccatissimo' in a else 1
def isku(t): x=t-J['bar'][bisect.bisect_right([b[0] for b in J['bar']],t+.01)-1][0]; return 1 if x<.02 else .95 if abs(x-round(x))<.02 else .88
def tilat(k):
    f=dyn(k); tp=tapa(k); L=[n for n in N[k] if not n[7]]; ohi=set()
    for i,(t,d,p,a,sl,vo,st,g,h) in enumerate(L):
        if i in ohi: continue
        tr=[x for x in a if x[0]=='R']; s=T(t); e=T(t+d)-s; v=100*f(t)*paino(a)*isku(t); par=None
        if tr and tr[0].endswith('start'):                  # kahden sävelen tremolo
            for j in range(i+1,min(i+8,len(L))):
                if j not in ohi and any(x.endswith('stop') for x in L[j][3]) and L[j][0]>t: par=L[j]; ohi.add(j); break
        if tr and tr[0].endswith('stop') and not par: tr=[]
        yield t,d,p,a,s,e,v,tr,par,tp(t),st
for k,(w,_,_) in PAIKAT.items():
    for t,d,p,a,s,e,v,tr,par,tp,st in tilat(k):
        z=e*(.5 if 'staccato' in a else .35 if 'staccatissimo' in a else 1.0 if e<.2 else .95); K=f'{w}@{"tb1" if k=="tb2" else k}'
        if k in ('v1','v2','va','vc','cb') and tp!='arco':
            if tp=='pizz': O.append(('teorbi@vcp' if k in('vc','cb') else 'harppu@v1p',s,max(z,.3),p,v)); continue
            O.append(('luut@v1p',s,.12,p+12 if p<48 else p,v)); O.append((K,s,.07,p,v*.6)); continue
        if tr:
            h=.25 if tr[0][1]=='2' else .5
            if par:
                e=T(par[0]+par[1])-s; q=max(.07,(T(t+h/2)-s)); m=int(e/q+.5)
                for i in range(m): O.append((K,s+i*q,q,p if i%2==0 else par[2],v*(1 if i==0 else .85)))
            else:
                m=max(1,int(d/h+.01)); q=e/m
                for i in range(m): O.append((K,s+i*q,q*.95,p,v*(1 if i%2==0 else .84)))
        elif 'trill-mark' in a: O.append((K,s,z,p,v)); TAIV.append((K,s,e*.94,1))
        else: O.append((K,s,z,p,v))
# ---------------------------------------------------------------- piano: luukapulat, dulcimer ja cembalo
VARI=[(0,'luut'),(518,'harppu'),(628,'lasi'),(676,'luut')]
LH=sorted({n[0] for n in N['piano'] if n[2]<52}); SOI={}
for n in N['piano']:
    if n[2]>=57 and not n[7]: SOI.setdefault(round(n[0],3),set()).add(n[2])
def chippiano(t,x,z,p,v,e):                                  # pulssi johtaa, SID-basso alla; pitkät soinnut arpeggiona yhdellä äänellä kuten C64:llä
    c=sorted(SOI.get(round(t,3),())); hidas=518<=t<628
    if 628<=t<676: S.extend([('rasia@pf',x,z,p,v),('vibra@pf',x,z*1.2,p,v)]); return
    if hidas: S.append(('kantti@pf',x,z,p,v)); return
    if p>=57 and len({q%12 for q in c})>=3 and e>=.17:
        if p==c[-1]: S.append(('pulssi@pf',x,z,p,v))
        elif p in [q for q in c if q<c[-1] and all(q%12!=o%12 or q>=o for o in c[:-1])][-4:]: S.append(('arp@pf',x,max(z,.18),p,v))
        return
    S.append(('pulssi@pf',x,z,p,v))
    if p>=60: S.append(('luut@pf',x,min(z,.4),p,v))
    if p<=52: S.append(('sid@pf' if p<43 else 'clavi@pf',x,z,p,v))
for t,d,p,a,s,e,v,tr,par,_,st in tilat('piano'):
    vari=VARI[bisect.bisect_right([x for x,_ in VARI],t+.02)-1][1]; ly='staccato' in a or 'staccatissimo' in a
    if 'arpeggiate' in a:
        ch=sorted(n[2] for n in N['piano'] if abs(n[0]-t)<.001); s+=min(.022*ch.index(p),.16)
    z=max(e*(.6 if ly else 1.05),.16)
    if not ly and p<52 and z<1.2:                            # pedaali: basso soi seuraavaan bassoon
        i=bisect.bisect_right(LH,t+.01); z=max(z,min(1.2,T(LH[i])-s if i<len(LH) else 1.2))
    if tr: m=max(1,int(d/.5+.01)); L=[(s+i*e/m,e/m) for i in range(m)]
    else: L=[(s,z)]
    for x,z in L:
        if CHIP: chippiano(t,x,z,p,v,e)
        elif vari=='luut':
            S.append(('dulcimer@pf',x,z,p,v))
            if p>=55: S.append(('luut@pf',x,min(z,.5),p,v))
            if p<=55: S.append(('cembalo@pf',x,z,p,v))
        elif vari=='harppu': S+=[('harppu@pf',x,z*1.15,p,v*1.1),('dulcimer@pf',x,z,p,v*.42)]
        else: S+=[('lasi@pf',x,z,p,v),('harppu@pf',x,z*1.2,p,v)]
VALK=[p for p in range(20,110) if p%12 in (0,2,4,5,7,9,11)]
def gliss(a,b,p0,p1,v0,v1):                                  # luukapulat päästä päähän valkoisia pitkin
    q=[p for p in VALK if min(p0,p1)<p<max(p0,p1)]; q=q if p1>p0 else q[::-1]
    for i,p in enumerate(q):
        x=T(a)+(T(b)-T(a))*(i+1)/(len(q)+1); v=v0+(v1-v0)*i/len(q); S.append(('luut@pf',x,.12,p,v)); S.append(('pulssi@pf' if CHIP else 'dulcimer@pf',x,.12,p,v*.45))
# ---------------------------------------------------------------- lyömäsoittimet
def lyo(w,x,p,v,d=.4): S.append((w+'@ly',x,d,p,v))
for t,d,p,a,s,e,v,tr,par,_,st in tilat('timp'):
    if tr or 'trill-mark' in a or 'wavy-line' in a:
        i=0
        while i*.082<e-.03: lyo('nakkarat',s+i*.082,p-12,v*(1 if i==0 else .74 if i%2 else .82),.25); i+=1
    else: lyo('nakkarat',s,p-12,v)
if not CHIP:
    for t,d,p,a,s,e,v,tr,par,_,st in tilat('piatti'): lyo('nahka',s,54,v,.5); lyo('sota',s,40,v*.6,1.2)
    for t,d,p,a,s,e,v,tr,par,_,st in tilat('tri'):
        for i in range(max(1,int(e/.1)) if tr or 'trill-mark' in a or 'wavy-line' in a else 1): lyo('tiuut',s+i*.1,100,v*(.9 if i%2==0 else .7),.1)
    for t,d,p,a,s,e,v,tr,par,_,st in tilat('tam'): lyo('kello',s,38,v*1.1,5); lyo('sota',s,31,v*.8,2)
else:                                                      # kohinarummut (GM-kanava 10): symbaalit partituurista, komppi omaa
    for k,p in (('piatti',49),('tri',81),('tam',57)):
        for t,d,_,a,s,e,v,tr,par,_,st in tilat(k):
            for i in range(max(1,int(e/.1)) if k=='tri' and (tr or 'trill-mark' in a or 'wavy-line' in a) else 1): lyo('sarja',s+i*.1,p,v,.1)
            if k!='tri': lyo('sarja',s,36,v)
    def komppi(a,b,g,basso,virveli,hatut):                   # iskut tahdin alusta
        for t,_,l in J['bar']:
            if a-.1<=t<b-.1:
                for L,p,h in((basso,36,1),(virveli,38,.8),(hatut,42,.5)):
                    for x in L:
                        if x<l-.01: lyo('sarja',T(t+x),p,100*g*h*(1 if x==0 else .9))
    H=[.0,.5,1,1.5]
    komppi(724,756,.55,[0],[],H); komppi(756,828,.7,[0],[1],H); komppi(828,860,.85,[0],[1],H); komppi(860,1142,.75,[0],[1],H)
    komppi(1514,1562,.85,[0],[1],H); komppi(1660,1692,.8,[0,1,2,3],[],[.5,1.5,2.5,3.5]); komppi(1692,1756,.95,[0,2],[1,3],[0,.5,1,1.5,2,2.5,3,3.5])
# ---------------------------------------------------------------- kuoro
SAE=[]; RAJ={'S':(60,77),'A':(57,72),'T':(48,67),'B':(38,55)}; KES={'S':69,'A':64,'T':57,'B':47}; RIITA=[]
KAIK=[(n[0],n[0]+n[1],n[2],k) for k in N if k not in('timp','piatti','tri','tam') for n in N[k]]
def ikkuna(a,b):
    for x,y,p,k in KAIK:
        o=min(b,y)-max(a,x)
        if o>.01: yield p,o,k,x
def sointu(a,b):
    w=[0]*12; bas=None
    for p,o,k,x in ikkuna(a,b):
        w[p%12]+=o*(1.5 if x<=a+.02 else 1)
        if x<=a+.3*(b-a) and (bas is None or p<bas): bas=p
    W=sum(w) or 1; best=None
    for r in range(12):
        for q in ((0,4,7),(0,3,7),(0,3,6)):
            m=[(r+x)%12 for x in q]; v=sum(w[p] for p in m)-.7*sum(w[p] for p in range(12) if p not in m)+(.12*W if bas is not None and bas%12==r else 0)
            if best is None or v>best[0]: best=(v,m)
    return [p for p in best[1] if w[p]>.05*W],bas
def pisin(k,t,d,ylin=True):                                 # stemman sävel tavun kohdalla; tauolla edellinen sävel jatkuu
    c=[n for n in N[k] if n[0]-.12<=t<n[0]+n[1]-.03 and not n[7]] or [n for n in N[k] if t<=n[0]<t+d]
    if not c: a=max(n[0] for n in N[k] if n[0]<t); c=[n for n in N[k] if n[0]==a]
    return (max if ylin else min)(c,key=lambda n:n[2])[2]
def sijoita(L,v):
    lo,hi=RAJ[v]; sh=max((-36,-24,-12,0,12,24),key=lambda h:(sum(lo<=p+h<=hi for p in L),-abs(sum(L)/len(L)+h-KES[v])))
    return [p+sh-12*(p+sh>hi)+12*(p+sh<lo) for p in L]
def laula(t,txt,du,g=0,uni=None,osat='SATB',yla=None,svl=None):
    syl=[]                                                   # '+' jatkaa edellisen tavun vokaalia uudelle sävelelle
    for w in txt.split():
        if w=='+': syl.append('+'); continue
        x=w.split('-'); syl+=[' '+x[0]]+x[1:]
    kest=[]
    for x in du.split(): a,_,k=x.partition('*'); kest+=[float(a)]*int(k or 1)
    assert len(kest)==len(syl),(txt,len(kest),len(syl)); ON=[]; u=t+(.07 if t>1690 else .046 if t>434 else 0)
    for d in kest: ON.append((u,d)); u+=d
    for i,s in enumerate(syl):
        if s=='+': syl[i]=re.findall('[aeiouy]',''.join(syl[:i]))[-1]
    if svl: R={v:sijoita(svl[v] if isinstance(svl,dict) else svl,v) for v in osat}
    elif uni: L=[pisin(uni,a,d) for a,d in ON]; R={v:sijoita(L,v) for v in osat}; print('  %7.1f %-34s'%(t,txt[:34]),' '.join('c c# d eb e f f# g ab a bb b'.split()[p%12] for p in L))
    else:
        L=sijoita([pisin(yla,a,d) for a,d in ON],'S'); R={v:[] for v in 'SATB'}; ed=dict(KES)
        for (a,d),s in zip(ON,L):
            c,bas=sointu(a,a+d); c=c or [s%12]
            def lah(v,ps,yl=99,al=0):
                r=[p for p in range(RAJ[v][0],RAJ[v][1]+1) if p%12 in ps]; q=[p for p in r if al<=p<=yl] or r; return min(q,key=lambda p:abs(p-ed[v])+.25*abs(p-KES[v]))
            b=lah('B',[bas%12] if bas is not None else c); pu=[p for p in c if p not in(s%12,b%12)]
            al=lah('A',pu or [p for p in c if p!=s%12] or c,s-1); te=lah('T',[p for p in pu if p!=al%12] or [p for p in c if p!=al%12] or c,al-1,b)
            for v,p in zip('SATB',(s,al,te,b)): R[v].append(p); ed[v]=p
        R={v:R[v] for v in osat}
    for v in osat:
        for (a,d),p,s in zip(ON,R[v],syl):
            r=sum(o for q,o,k,_ in ikkuna(a,a+d) if (q-p)%12 in(1,11) and o>=.3); ok=sum(o for q,o,k,_ in ikkuna(a,a+d) if (q-p)%12==0)
            if r>.5*d and r>ok: RIITA.append((round(a,1),s,v,p))
        cur=[]
        for i,(a,d) in enumerate(ON):
            if len(cur)>=6 and syl[i][0]==' ' and len(ON)-i>=3: SAE.append((v,cur,g)); cur=[]
            cur.append((a,d,R[v][i],syl[i]))
        SAE.append((v,cur,g))
exec(open(__file__.replace('sovitus.py','laulu.py')).read())
def sido(a): return (' ' if a[0]==' ' else '')+(''.join(c for c in a if c in 'aeiou') or a.strip())
L=[]; NR={}
for v,*x in [('S','luuranko',1.32,.6,1.6,0,-.2,0,0),('S','luuranko',1.42,.8,1.6,-2,-.45,7,38),('A','luuranko',1.24,.7,1.6,-1,.2,-4,4),('A','luuranko',1.18,.9,1.6,-3,.5,6,46),
 ('T','luuranko',1.10,.8,1.6,0,.3,4,3),('T','luuranko',1.15,1,1.6,-2,.55,-7,42),('B','luuranko',1.0,.8,1.6,0,-.1,0,0),('B','luuranko',.94,1,1.6,-1,-.5,-5,30),('B','luuranko',.86,1,1.6,-1,.05,5,55)]:
    NR[v]=NR.get(v,0)+1; P=[]
    for s,q,g in SAE:
        if s!=v: continue
        z=[(y,p,T(a+d)-T(a)) for a,d,p,y in q]; y,p,d=z[-1]; z[-1]=(y,p,max(d-.07,d*.8))
        P.append((T(q[0][0]),g,[(sido(y) if NR[v]>1 and i else re.sub('s$','',y) if 0<i<len(z)-1 else y,p,d) for i,(y,p,d) in enumerate(z)]))
    P.sort(key=lambda q:q[0]); L.append((x,P))
    for a,b in zip(P,P[1:]):
        if a[0]+sum(z[2] for z in a[2])>b[0]+.01: print('säkeet limittäin',v,a[0],b[0])
kuoro('kuoro.txt',L)
with open('kuoro.txt','a') as f:
    for aani,t,db,txt in PUHE: f.write(f'V\t{aani}\t1\t1\t1\t0\t0\t0\t0\nS\t{t:.3f}\t{db}\t{txt}\n')
# ---------------------------------------------------------------- MIDI
SOLO={'dulcimer@pf':(-33,60),'luut@pf':(-37,70),'cembalo@pf':(-41,50),'harppu@pf':(-33,60),'lasi@pf':(-33,70)}
if CHIP: SOLO={'pulssi@pf':(-34,60),'kantti@pf':(-34,60),'luut@pf':(-41,70),'sid@pf':(-34,60),'clavi@pf':(-38,50),'arp@pf':(-35,76),'rasia@pf':(-38,70),'vibra@pf':(-36,54)}
LY=dict(sarja=(84,64),sota=(92,64),nahka=(78,64),nakkarat=(100,56),tiuut=(70,90),kello=(100,64))
def cc(w):
    i,_,k=w.partition('@')
    if i=='sarja': return (1,)+LY[i]
    if k=='ly': return (NUM[i],)+LY[i]
    d,pa=SOLO.get(w) or ((PAIKAT[k[:-1]][1]-(1 if i!='luut' else 5),PAIKAT[k[:-1]][2]) if k.endswith('p') else PAIKAT[k][1:])
    return (NUM[i],int(max(1,min(127,100*10**((d-MIT[NUM[i]])/20)))),pa)
def kirjoita(f,L):
    L.sort(key=lambda x:x[1]); seur={}; Z=[]; VAL={}
    for w,t,d,p,v in reversed(L):                            # sama sävel uudestaan: edellinen loppuu ensin
        u=seur.get((w,p))
        if u is not None and u-t<.03: continue
        if u is not None: d=min(d,u-t-.011)
        seur[w,p]=t; Z.append((w,t,d,p,v))
    Z=Z[::-1]
    for w,t,d,*_ in Z: VAL.setdefault(w,[]).append((t,t+d))
    KAN={w:w for w in VAL}; paat=sorted(VAL,key=lambda w:-len(VAL[w]))
    def lim(a,b):
        B=sorted(VAL[b]); A=[x for x,_ in B]
        return any(any(u<y and x<z for u,z in B[max(0,bisect.bisect_left(A,x)-12):bisect.bisect_right(A,y)]) for x,y in VAL[a])
    while len(paat)>15:
        for w in reversed(paat):
            k=next((x for x in paat if x!=w and '@ly' not in x+w and 'arp@' not in x+w and not any(lim(a,b) for a in KAN if KAN[a]==x for b in KAN if KAN[b]==w)),None)
            if k: KAN={a:k if b==w else b for a,b in KAN.items()}; paat.remove(w); break
        else: sys.exit('liikaa soittimia %s'%paat)
    Y=Yhtye({w:cc(w) for w in paat if w!='sarja@ly'},11)
    if 'sarja@ly' in paat: Y.ch['sarja@ly']=9; Y.ev['sarja@ly']=[(0,bytes((0xC9,0))),(0,bytes((0xB9,7,LY['sarja'][0])))]
    nyt={w:w for w in paat}
    for w,t,d,p,v in Z:
        k=KAN[w]
        if nyt[k]!=w: c=Y.ch[k]; a,b,q=cc(w); nyt[k]=w; Y.ev[k]+=[(int(t*1000)-8,bytes(x)) for x in((0xC0|c,a-1),(0xB0|c,7,b),(0xB0|c,10,q))]
        while p<24: p+=12
        Y.n(k,t,d,p,v)
    for w,t,d,up in TAIV:
        if w not in KAN: continue
        k=KAN[w]; x=t+.012; on=True
        def tv(x,st): y=max(0,min(16383,int(8192+8191*st/2))); Y.ev[k].append((int(x*1000),bytes((0xE0|Y.ch[k],y&127,y>>7))))
        while x<t+d-.03: tv(x,up if on else 0); x+=.04; on=not on
        tv(min(x,t+d-.01),0)
    Y.kirjoita(f+'.mid',T(LOPPU)+4)
    open(f+'.mid.cfg','w').write('[program 48]\nvolume = 2.4\ndecay = 0.45\n' if CHIP else open(__file__.replace('totentanz/sovitus.py','verdi-dies-irae/rummut.cfg')).read())
    print(f,len(Z),'nuottia',len(VAL),'soitinta',len(paat),'kanavaa')
kirjoita('orkesteri',O); kirjoita('piano',S)
print('kesto %.0f s'%T(LOPPU),len(SAE),'säettä; riidat',RIITA[:30],len(RIITA))
