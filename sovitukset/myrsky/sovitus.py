# Beethoven: pianosonaatti nro 17 d-molli op. 31 nro 2, "Myrsky", fantasy-pankin orkesterille ja kuiskaajan kuorolle.
#   python3 sovitus.py nuotit.json OSA     (OSA = 1, 2 tai 3; nuotit.json tulee lue.py:stä)
# Soittimet soittavat pianon nuotit. Sanat ovat oma suomennosmukaelma Arielin laulusta (Shakespeare, Myrsky I.2, "Full fathom five").
import sys,json,re,bisect
from apu import Yhtye,kuoro
OSA=sys.argv[2]; R=json.load(open(sys.argv[1]))[OSA]; LOPPU=R['loppu']; HANTA=4
NUM=dict(rebec=41,fiideli=42,gamba=43,bassogamba=44,psalttari=46,harppu=47,luut=14,dulcimer=1,teorbi=33,traverso=74,skalmeija=69,krumm=72,busine=57,sackbut=58,
 positiivi=18,lasi=11,kello=15,nakkarat=48,sota=117,nahka=118)
MIT={41:-30.9,42:-31.1,43:-31.9,44:-33.5,46:-41.6,47:-36.3,14:-38.3,1:-28.1,33:-30.3,74:-26.1,69:-30,72:-26.4,57:-24.7,58:-26.5,18:-26.3,11:-32.9}
#           taso dB, paikka
TASO=dict(rebec=(-29.5,42),fiideli=(-31.5,54),gamba=(-31,80),bassogamba=(-31,66),teorbi=(-31,60),psalttari=(-39.5,34),harppu=(-34,50),luut=(-39,88),dulcimer=(-34,58),
 traverso=(-31,82),skalmeija=(-31,74),krumm=(-34,48),busine=(-31,46),sackbut=(-31,86),positiivi=(-37,64),lasi=(-35,76))
LY=dict(sota=(92,64),nahka=(78,64),nakkarat=(100,56),kello=(96,64))
def cc(w):
    i,_,k=w.partition('@')
    if k=='ly': return (NUM[i],)+LY[i]
    d,pa=TASO[i]; return (NUM[i],int(max(1,min(127,100*10**((d-MIT[NUM[i]])/20)))),pa)
def B(b):                                                  # tahdin alku iskuina
    return next((t for t,x in R['bar'] if x==b),0)
exec(open(__file__.replace('sovitus.py','osat.py')).read().split('# ==== KUORO JA LYOMAT')[0])
m=M[OSA]
# ---------------------------------------------------------------- aika: lähteen tempovaihdot, omat nopeudet, loppuhidastus
Q=[]
for t,q in R['tempo']:
    if Q and Q[-1][0]==t: Q.pop()
    Q.append((t,m['tempo'].get(q,q)))
for k in range(8): Q.append((LOPPU-m['rit']*(1-k/8),Q[-1][1]*(.955 if k else 1)))
Q.sort(); T0=[m.get('alku',1.)]
for (a,q),(b,_) in zip(Q,Q[1:]): T0.append(T0[-1]+(b-a)*60/q)
QA=[a for a,_ in Q]
def T(t): i=max(0,bisect.bisect_right(QA,t+1e-9)-1); return T0[i]+(t-QA[i])*60/Q[i][1]
# ---------------------------------------------------------------- voimakkuus
V=dict(pp=.5,p=.62,mp=.7,mf=.78,f=.93,ff=1.05); DY=[(0.,.62,None)]; SF=set()
for t,x in sorted(R['D'],key=lambda q:q[0]):
    if 'sf' in x: SF.add(round(t,2)); continue
    if x in V: DY.append((t,V[x],None))
    elif x=='fp': DY+=[(t,V['f'],None),(t+.9,V['p'],None)]
    elif x and x[0] in '<>': DY.append((t,None,x[0]))
def dyn(t):
    i=bisect.bisect_right([d[0] for d in DY],t+.02)-1; j=i
    while DY[j][1] is None: j-=1
    v=DY[j][1]
    if DY[i][2]:                                           # kiila seuraavaan merkkiin, enintään 16 iskua
        a=DY[i][0]; n=next((d for d in DY[i+1:] if d[1]),None); b,y=(n[0],n[1]) if n and n[0]-a<=16 else (a+4,v)
        if (y-v)*(1 if DY[i][2]=='<' else -1)<=.02: y=v*(1.25 if DY[i][2]=='<' else .8)
        return v+(y-v)*min(1,(t-a)/max(.5,b-a))
    return v
# ---------------------------------------------------------------- soitto
S=[]; TAIV=[]; NN=R['N']; RYHMA={}
for n in NN: RYHMA.setdefault((round(n[0],3),n[4]),[]).append(n[2])
BT=[t for t,_ in R['bar']]; PK=[(t,x) for t,x in R['ped']]
def ped(t):                                                # pedaalin nosto, jos pedaali on alhaalla
    i=bisect.bisect_right([a for a,_ in PK],t+.01)-1
    return next((a for a,x in PK[i+1:] if x==0),LOPPU) if i>=0 and PK[i][1]==1 else None
KORU=[n for n in NN if n[6]]; NAPP=('harppu','lasi','psalttari','dulcimer','teorbi','luut')
def koruaika(n):                                           # peräkkäiset etuheleet ennen iskua
    k=[x for x in KORU if abs(x[0]-n[0])<.001]; i=k.index(n); w=m['koru'] if len(k)>3 else .09; return T(n[0])-w*(len(k)-i),w
for n in NN:
    t,d,p,a,st,vo,g=n; s=T(t); e=T(t+d)-s; f=dyn(t); x=t-BT[max(0,bisect.bisect_right(BT,t+.01)-1)]
    if g: s,e=koruaika(n); e*=1.1
    v=100*f*(1 if x<.02 else .95 if abs(x-round(x))<.02 else .88)*(1.22 if round(t,2) in SF or 'sf' in a else 1.1 if 'accent' in a else 1)*(.85 if g else 1)
    G=RYHMA[round(t,3),st]; ryh=sorted(G)
    if 'arp' in a: s+=min(.03 if e<2 else .07,.5/len(ryh))*ryh.index(p)
    L=next(r for r in reversed(m['soit']) if r[0]<=t+.01)[1+(st==0)]
    for q in L.split():
        i,_,o=q.partition(':'); o=o.split(':') if o else []; gain=1; ok=True
        for c in o:
            if c=='y': ok&=p==ryh[-1]                      # y ylin, l alin, s muut kuin ylin, P pitkä, K lyhyt, h korkea, m matala, f vain fortessa
            elif c=='l': ok&=p==ryh[0]
            elif c=='s': ok&=p!=ryh[-1]
            elif c=='P': ok&=d>=.9
            elif c=='K': ok&=d<.9
            elif c=='h': ok&=p>=67
            elif c=='m': ok&=p<67
            elif c=='f': ok&=f>.85
            else: gain=float(c)
        if not ok: continue
        z=e*(.5 if 'stacc' in a else .3 if 'stacciss' in a else 1.02 if e<.25 else .96); u=ped(t)
        if i in NAPP and 'stacc' not in a: z=max(z,.25)
        if i in ('harppu','lasi') and u: z=max(z,min(T(u)-s,7))
        w=i+'@'
        if ('turn' in a or 'turn1' in a) and i not in NAPP:  # kaksoiskoru sävelen lopussa
            h=.1; S.append((w,s,max(.1,e-4*h),p,v*gain))
            for k,y in enumerate((2,0,-1,0)): S.append((w,s+e-(4-k)*h,h,p+y,v*gain*.9))
            continue
        S.append((w,s,z,p,v*gain))
        if ('trill' in a or 'trill1' in a) and i not in NAPP: TAIV.append((w,s,e*.94,1 if 'trill1' in a else 2))
def lyo(w,x,p,v,d=.4): S.append((w+'@ly',x,d,p,v))
def pam(t,v=1.,p=38): lyo('sota',T(t),p,100*dyn(t)*v,1.6); lyo('nahka',T(t),48,80*dyn(t)*v,.2)
def jyrina(a,b,v0,v1,p=43):
    x=T(a); k=0
    while x<T(b): lyo('nakkarat',x,p,(v0+(v1-v0)*(x-T(a))/(T(b)-T(a)))*(1 if k%2==0 else .8),.3); x+=.082; k+=1
# ---------------------------------------------------------------- kuoro
SAE=[]; RAJ={'S':(60,77),'A':(57,72),'T':(48,67),'B':(38,55)}; KES={'S':69,'A':64,'T':57,'B':47}; RIITA=[]
def ikkuna(a,b):
    for n in NN:
        if n[0]>=b: break
        o=min(b,n[0]+n[1])-max(a,n[0])
        if o>.01: yield n[2],o,'p',n[0]
NN.sort(key=lambda n:n[0]); N_='c c# d eb e f f# g ab a bb b'.split()
def savelet(s): return [N_.index(x[:-1])+12*(int(x[-1])+1) for x in s.split()]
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
def sijoita(L,v):
    lo,hi=RAJ[v]; sh=max((-36,-24,-12,0,12,24),key=lambda h:(sum(lo<=p+h<=hi for p in L),-abs(sum(L)/len(L)+h-KES[v])))
    return [p+sh-12*(p+sh>hi)+12*(p+sh<lo) for p in L]
def laula(t,txt,du,g=0,osat='SATB',yla=None,svl=None):
    syl=[]                                                   # '+' jatkaa edellisen tavun vokaalia uudelle sävelelle
    for w in txt.split():
        if w=='+': syl.append('+'); continue
        x=w.split('-'); syl+=[' '+x[0]]+x[1:]
    kest=[]
    for x in du.split(): a,_,k=x.partition('*'); kest+=[float(a)]*int(k or 1)
    assert len(kest)==len(syl),(txt,len(kest),len(syl)); ON=[]; u=t
    for d in kest: ON.append((u,d)); u+=d
    for i,s in enumerate(syl):
        if s=='+': syl[i]=re.findall('[aeiouyäö]',''.join(syl[:i]))[-1]
    if svl: R={v:sijoita(svl[v] if isinstance(svl,dict) else svl,v) for v in osat}
    else:
        L=sijoita(savelet(yla),'S'); R={v:[] for v in 'SATB'}; ed=dict(KES)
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
exec(open(__file__.replace('sovitus.py','osat.py')).read().split('# ==== KUORO JA LYOMAT')[1])
def sido(a): return (' ' if a[0]==' ' else '')+(''.join(c for c in a if c in 'aeiouyäö') or a.strip())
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
L=[q for q in L if q[1]]
for x,P in SOOLO: L.append((x,P))
kuoro('kuoro.txt',L)
with open('kuoro.txt','a') as f:
    for aani,t,db,txt in m.get('puhe',[]): f.write(f'V\t{aani}\t1\t1\t1\t0\t0\t0\t0\nS\t{t:.3f}\t{db}\t{txt}\n')
# ---------------------------------------------------------------- MIDI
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
    Y.kirjoita(f+'.mid',T(LOPPU)+HANTA)
    open(f+'.mid.cfg','w').write(open(__file__.replace('myrsky/sovitus.py','verdi-dies-irae/rummut.cfg')).read())
    print(f,len(Z),'nuottia',len(VAL),'soitinta',len(paat),'kanavaa')
kirjoita('osa',S)
print('osa',OSA,'%.0f s'%T(LOPPU),len(SAE),'säettä; riidat',RIITA[:14],len(RIITA))
