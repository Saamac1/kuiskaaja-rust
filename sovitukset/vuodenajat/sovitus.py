# Vivaldi: Neljä vuodenaikaa (op. 8 nro 1-4) kuiskaajan kuorolle ja midisidiousin fantasy-pankille.
#   python3 sovitus.py nuotit.json OSA      (OSA = spring1 ... winter3; nuotit.json tulee pura.py:stä)
# Orkesteri soittaa Mutopian partituurin nuotit. Kuoro laulaa Vivaldin partituuriin painetut sonetit niissä kohdissa, joihin
# säkeet on merkitty: rytmi on annettu tässä, sävelet luetaan orkesterin soinnuista, joten kuoro ei voi laulaa ohi harmonian.
import sys,json,re,bisect
from apu import Yhtye,kuoro
OSA=sys.argv[2]; D=json.load(open(sys.argv[1]))[OSA]
NUM=dict(rebec=41,fiideli=42,gamba=43,bassogamba=44,jouhikko=45,psalttari=46,harppu=47,luut=14,laatat=13,cembalo=7,dulcimer=1,luuttu=25,teorbi=33,
 traverso=74,nokka=75,luuhuilu=78,krumm=72,dulciaani=71,busine=57,sackbut=58,portatiivi=17,positiivi=18,harmoni=21,liira=22,kellot=10,lasi=11,malja=12,
 tiuut=113,kello=15,nakkarat=48,sota=117,nahka=118)
# mitattu soittotaso (dB) nuotilla, jonka voimakkuus on 100: siitä lasketaan kanavan taso
MIT={41:-30.9,42:-31.1,43:-31.9,44:-33.5,45:-33.7,46:-41.6,47:-36.3,14:-38.3,13:-32,7:-31.1,1:-28.1,25:-32.6,33:-30.3,74:-26.1,75:-26.1,78:-26.1,72:-26.4,
 71:-28.6,57:-24.7,58:-26.5,17:-24.1,18:-26.3,21:-23.3,22:-24.3,10:-30.6,11:-32.9,12:-29.5,113:-34.7,15:-30.1,48:-38.6,117:-30.9,118:-35.6}
PAN=dict(solo=60,v1=40,v2=86,va=74,vc=60,ko=50,ly=64,x=64,li=96)
# ---------------------------------------------------------------- tahdit ja lähteen korjaukset
def tahti(b):
    k=OSA
    if k=='spring1': return .5+4*(b-1)
    if k=='summer1': return 1.5*(b-1) if b<=31 else 45+4*(b-31) if b<=52 else 129+1.5*(b-52)
    return {'spring2':3,'spring3':6,'summer2':4,'summer3':3,'autumn1':4,'autumn2':3,'autumn3':1.5,'winter1':4,'winter2':4,'winter3':1.5}[k]*(b-1)
KOLME=OSA in ('spring3','summer1','autumn3','winter3')
def korjaa():
    if OSA=='spring3':                                     # vanhan LilyPondin oktaavit << >> -kohtien jälkeen
        for q in D['solo']:
            if q[0]>=127.5: q[2]+=12
            if q[0]>=288: q[2]+=12
            if q[0]>=471: q[2]+=12
    if OSA=='autumn1':
        for q in D['solo']:
            if 92<=q[0]<107.9: q[2]+=12
        for s in ('solo','v1','v2'):                       # tahti 2 kuten tahti 5
            D[s]=[q for q in D[s] if q[4]!=2]+[[q[0]-12,q[1],q[2]+12,q[3],2,[]] for q in D[s] if q[4]==5]
    if OSA=='autumn3':                                     # palautusmerkki puuttuu (soolo ja basso soittavat h:n)
        for s in ('v1','v2'):
            for q in D[s]:
                if 92<=q[4]<=96 and q[2]%12==10: q[2]+=1
    for s in D: D[s].sort(key=lambda q:(q[0],q[2]))
korjaa(); LOPPU=max(q[0]+q[1] for s in D.values() for q in s)
# ---------------------------------------------------------------- soinnut
def ikkuna(a,b,osat=('solo','v1','v2','va','vc')):
    for s in osat:
        for q in D[s]:
            if q[0]>=b: break
            o=min(b,q[0]+q[1])-max(a,q[0])
            if o>.01: yield s,q,o
def sointu(a,b):                                           # soivat sävelluokat -> paras kolmisointu, siitä vain oikeasti soivat sävelet
    w=[0]*12; bas=None; bo=0
    for s,q,o in ikkuna(a,b):
        w[q[2]%12]+=o*(1.6 if s=='vc' else 1)*(1.5 if abs(q[0]-a)<.02 else 1)
        if s=='vc' and o*(1.5 if q[0]<=a+.02 else 1)>bo: bas=q[2]; bo=o*(1.5 if q[0]<=a+.02 else 1)
    if not sum(w): return [],None
    W=sum(w); ok=[p for p in range(12) if w[p]>.06*W]; best=None
    for r in range(12):
        for t in ((0,4,7),(0,3,7),(0,3,6)):
            m=[(r+x)%12 for x in t]; v=sum(w[p] for p in m)-.7*sum(w[p] for p in range(12) if p not in m)-(.05*W if t[2]==6 else 0)+(.12*W if bas is not None and bas%12==r else 0)-.04*W*sum(p not in ok for p in m)
            if best is None or v>best[0]: best=(v,m)
    return [p for p in best[1] if p in ok],bas
# ---------------------------------------------------------------- soitto
NUOT=[]; TAIV=[]                                           # (soitin@paikka, alku s, kesto s, sävel, voima)
def n(w,t,d,p,v): NUOT.append((w,t,d,p,v))
def yla(p,t):                                              # trillin ylempi sävel: kumpi asteikolla soi lähistöllä
    c=[0,0]
    for s,q,o in ikkuna(t-6,t+6):
        for k in (1,2):
            if q[2]%12==(p+k)%12: c[k-1]+=o
    return 1 if c[0]>c[1] else 2
exec(open(__file__.replace('sovitus.py','osat.py')).read())  # M: osien asetukset
m=M[OSA]
AIKA=[(a,b) for a,b in m['q']]                              # (isku, neljäsosaa minuutissa)
for k in range(8): AIKA.append((LOPPU-m.get('rit',3)*(1-k/8),AIKA[-1][1] if k==0 else AIKA[-1][1]*.957))
AIKA.sort(); T0=[m.get('alku',1.)]
for (a,qa),(b,_) in zip(AIKA,AIKA[1:]): T0.append(T0[-1]+(b-a)*60/qa)
def T(t):
    i=max(0,bisect.bisect_right([a for a,_ in AIKA],t)-1); return T0[i]+(t-AIKA[i][0])*60/AIKA[i][1]
DY=[(tahti(b) if not isinstance(b,str) else float(b[1:]),g) for b,g in m['dyn']]; DY.sort()
def dyn(t): return DY[max(0,bisect.bisect_right([a+1e-6-.02 for a,_ in DY],t)-1)][1]
def paino(t,b):
    x=t-tahti(b); u=1.5 if KOLME and OSA!='summer1' else 1
    return 1.0 if abs(x)<.01 else .95 if abs(x/u-round(x/u))<.01 else .88 if abs(x*2-round(x*2))<.01 else .8
def kerrokset(s,b):
    for os,b0,b1,L in m.get('poik',[]):
        if s==os and b0<=b<=b1: return L
    return m['soit'].get(s,[])
V1={(round(q[0],3),q[2]%12) for q in D['v1']}
for s in ('solo','v1','v2','va','vc'):
    for t,d,p,art,b,koru in D[s]:
        a=T(t); e=T(t+d)-a; tutti=s=='solo' and (round(t,3),p%12) in V1; v=100*dyn(t)*paino(t,b)*(.72 if tutti else 1)
        lyh=any(x.startswith('stacc') for x in art); leg='(' in art or e<.16
        if koru and s!='vc':                                # etuhele vie puolet sävelestä
            for w,g,tr,*o in kerrokset(s,b): n(f'{w}@{s}',a,e*.5,koru[-1]+tr,v*g)
            a+=e*.48; e*=.52
        for w,g,tr,*o in kerrokset(s,b):
            o=o[0] if o else ''; k=f'{w}@{s}'; q=p+tr; z=e*(.5 if lyh or 'l' in o else 1.03 if leg else .93)
            if 'R32' in art and w not in ('harppu',):       # tremolo
                h=(T(t+.125)-T(t)) if b else .08; h=max(h,.075)
                for i in range(int(e/h+.5)): n(k,a+i*h,h,q,v*g*(1 if i%4==0 else .8))
            elif ('trill' in art or 'mordent' in art) and 'n' not in o:
                n(k,a,z,q,v*g); TAIV.append((k,a,e*.94 if 'trill' in art else min(e,.28),yla(p,t)))
            else: n(k,a,z,q,v*g)
def jatko(askel,soitin='cembalo',g=1,osat=1,b0=1,b1=999,strum=.018,koko=1):    # continuo: soinnut basson päälle
    t=tahti(b0); ed=None
    while t<min(LOPPU-.01,tahti(b1+1)):
        c,bas=sointu(t,t+askel)
        if len(c)>=2 and (bas is not None or osat==0):
            b=bisect.bisect_right([tahti(i) for i in range(1,200)],t+.01); vah=abs(t-tahti(b))<.01
            if c!=ed or vah or koko:
                H=sorted(57+((x-57)%12) for x in c)+[69+((c[0]-69)%12)]
                for i,p in enumerate(H): n(f'{soitin}@ko',T(t)+i*strum,(T(t+askel)-T(t))*.95,p,84*g*dyn(t)*(1 if vah else .85))
            ed=c
        t+=askel
def lyo(w,t,p,v,d=.4): n(f'{w}@ly',t if t>=0 else 0,d,p,v)
def sota(b,v=110,p=38): lyo('sota',T(b),p,v,1.6); lyo('nahka',T(b),48,v*.9,.2)
def jyrina(a,b,v0,v1,askel=.085,p=43):                     # patarumpujen pärinä
    x=T(a); y=T(b); k=0
    while x<y: f=(x-T(a))/(y-T(a)); lyo('nakkarat',x,p,(v0+(v1-v0)*f)*(1 if k%2==0 else .8),.3); x+=askel; k+=1
m.get('lisa',lambda:None)()
# ---------------------------------------------------------------- kuoro
SAEKEET=[]; RAJ={'S':(60,77,69),'A':(57,72,64),'T':(48,67,57),'B':(39,55,47)}; RIITA=[]
def lauluksi(rivi):
    t0,txt,du,*o=rivi; o=o[0] if o else {}; g=o.get('g',0); osat=o.get('osat','SATB'); lah=o.get('s','v1')
    syl=[]
    for w in txt.split(): x=w.split('-'); syl+=[' '+x[0]]+x[1:]
    kest=[]
    for x in du.split():
        a,_,k=x.partition('*'); kest+=[float(a)]*int(k or 1)
    assert len(kest)==len(syl),(OSA,txt,len(kest),len(syl))
    ON=[]; t=t0
    for d in kest: ON.append((t,d)); t+=d
    ylin=[]
    for i,(t,d) in enumerate(ON):                          # sopraano: lähdestemman pisin sävel tavun kohdalla
        if 'uni' in o: ylin.append(o['uni'][i]); continue
        c,_=sointu(t,t+d); best=None
        for ls in dict.fromkeys((lah,'v1','v2')):
            for s,q,ov in ikkuna(t,t+d,(ls,)):
                z=ov*(1.3 if abs(q[0]-t)<.02 else 1)*(1.4 if q[2]%12 in c else .7)
                if best is None or z>best[0]+1e-6: best=(z,q[2])
            if best: break
        ylin.append(best[1] if best else None)
    ed=None
    for i in range(len(ylin)):
        if ylin[i] is None:
            c,_=sointu(ON[i][0],sum(ON[i])); x=ed or 69; ylin[i]=min((p for p in range(58,80) if p%12 in (c or [x%12])),key=lambda p:abs(p-x))
        ed=ylin[i]
    lo,hi,_=RAJ['S']; sh=max((-24,-12,0,12),key=lambda h:(sum(lo<=p+h<=hi for p in ylin),-abs(h)))
    ylin=[p+sh for p in ylin]; ylin=[p-12 if p>hi else p+12 if p<lo else p for p in ylin]
    out={v:[] for v in 'SATB'}; edt={v:RAJ[v][2] for v in 'SATB'}
    for (t,d),S,sy in zip(ON,ylin,syl):
        c,bas=sointu(t,t+d); yks=len(c)<=1 or 'uni' in o; pc=c or [S%12]
        def lahin(v,ps,yl=99,al=0):
            r=[p for p in range(RAJ[v][0],RAJ[v][1]+1) if p%12 in ps and al<=p<=yl] or [p for p in range(RAJ[v][0],RAJ[v][1]+1) if p%12 in ps]
            return min(r,key=lambda p:abs(p-edt[v])+.25*abs(p-RAJ[v][2]))
        B=lahin('B',[S%12] if yks else [bas%12] if bas is not None else [pc[0]])
        puut=[p for p in pc if p not in (S%12,B%12)]
        if yks: A=lahin('A',[S%12],S); Te=lahin('T',[S%12],A)
        else:
            A=lahin('A',puut or [p for p in pc if p!=S%12] or pc,S-1,55); puut2=[p for p in puut if p!=A%12] or [p for p in pc if p!=A%12] or pc
            Te=lahin('T',puut2,A-1,B)
        for v,p in zip('SATB',(S,A,Te,B)):
            out[v].append((t,d,p,sy)); edt[v]=p
            r=sum(ov for s,q,ov in ikkuna(t,t+d) if (q[2]-p)%12 in (1,11) and q[1]>=.2)
            if r>.5*d: RIITA.append((round(t,2),sy,v,p,round(r/d,2)))
    for v in osat:                                         # pitkä rivi jaetaan sananrajalta
        cur=[]
        for k,x in enumerate(out[v]):
            if len(cur)>=6 and x[3][0]==' ' and len(out[v])-k>=3: SAEKEET.append((v,cur,g)); cur=[]
            cur.append(x)
        SAEKEET.append((v,cur,g))
for r in m.get('laulu',[]): lauluksi(r)
def saie(q,g,ohi):
    a=T(q[0][0]); z=[(s,p,T(t+d)-T(t)) for t,d,p,s in q]; s,p,d=z[-1]; z[-1]=(s,p,max(d-.07,d*.8)); return (a,g,z)
def sido(a): return (' ' if a[0]==' ' else '')+(''.join(c for c in a if c in 'aeiou') or a.strip())
L=[]; NR={}
for v,*x in [('S','luuranko',1.32,.6,1.6,0,-.2,0,0),('S','luuranko',1.42,.8,1.6,-2,-.45,7,38),('A','luuranko',1.24,.7,1.6,-1,.2,-4,4),('A','luuranko',1.18,.9,1.6,-3,.5,6,46),
 ('T','luuranko',1.10,.8,1.6,0,.3,4,3),('T','luuranko',1.15,1,1.6,-2,.55,-7,42),('B','luuranko',1.0,.8,1.6,0,-.1,0,0),('B','luuranko',.94,1,1.6,-1,-.5,-5,30),('B','luuranko',.86,1,1.6,-1,.05,5,55)]:
    NR[v]=NR.get(v,0)+1; P=[]
    for s,q,g in SAEKEET:
        if s!=v: continue
        a,g,z=saie(q,g,0)
        z=[(sido(y) if NR[v]>1 and i else re.sub('s$','',y) if 0<i<len(z)-1 else y,p,d) for i,(y,p,d) in enumerate(z)]
        P.append((a,g,z))
    if P: L.append((x,P))
kuoro('kuoro.txt',L)
with open('kuoro.txt','a') as f:                           # kertojat: V-rivi ja S-rivi (puhe)
    for aani,t,db,txt in m.get('puhe',[]): f.write(f'V\t{aani}\t1\t1\t{1.0 if aani!="kuiskaus_selkea" else 1.1}\t0\t0\t0\t0\nS\t{t if t<900 else 0:.3f}\t{db}\t{txt}\n')
# ---------------------------------------------------------------- MIDI
TASO=m['taso']; NUOT.sort(key=lambda x:x[1]); VAL={}
seur={}; X=[]                                              # sama sävel uudestaan: edellinen loppuu ennen seuraavaa alkua, muuten sen loppu katkaisisi uuden
for w,t,d,p,v in reversed(NUOT):
    u=seur.get((w,p))
    if u is not None and u-t<.03: continue                 # sama sävel kahdesti yhtä aikaa
    if u is not None: d=min(d,u-t-.011)
    seur[w,p]=t; X.append((w,t,d,p,v))
NUOT=X[::-1]
for w,t,d,*_ in NUOT: VAL.setdefault(w,[]).append((t,t+d))
def limittain(a,b): return any(x<v+.01 and u<y+.01 for x,y in VAL[a] for u,v in VAL[b])
KAN={}                                                     # soitin -> kanavan pääsoitin: eri aikaan soittavat jakavat kanavan
ks=sorted(VAL,key=lambda w:-len(VAL[w])); paat=[]
for w in ks: KAN[w]=w; paat.append(w)
while len(paat)>15:
    for w in reversed(paat):
        k=next((x for x in paat if x!=w and '@ly' not in x+w and not any(limittain(u,v) for u in KAN if KAN[u]==x for v in KAN if KAN[v]==w)),None)
        if k: KAN={u:(k if x==w else x) for u,x in KAN.items()}; paat.remove(w); break
    else: sys.exit('liikaa soittimia '+OSA)
def cc(w):
    i,_,s=w.partition('@'); num=NUM[i]
    if s=='ly' and i in ('sota','nahka','nakkarat'): return (num,{'sota':92,'nahka':84,'nakkarat':92}[i],64)
    x=100*10**((TASO.get(w,TASO.get(s,-36))-MIT[num])/20); return (num,int(max(1,min(127,x))),PAN.get(s,64)+(8 if i in('psalttari','luut','laatat') else 0))
Y=Yhtye({w:cc(w) for w in paat},11); nyt={w:w for w in paat}
for w,t,d,p,v in NUOT:
    k=KAN[w]
    if nyt[k]!=w:
        c=Y.ch[k]; P,V,N=cc(w); nyt[k]=w; Y.ev[k]+=[(int(t*1000)-8,bytes(x)) for x in ((0xC0|c,P-1),(0xB0|c,7,V),(0xB0|c,10,N))]
    while p<24: p+=12
    Y.n(k,t,d,p,v)
def taivuta(w,t,st):
    w=KAN[w]
    x=max(0,min(16383,int(8192+8191*st/2))); Y.ev[w].append((int(t*1000),bytes((0xE0|Y.ch[w],x&127,x>>7))))
for w,t,d,up in TAIV:                                      # trilli: yksi jousenveto tai puhallus, sormi lyö taivutuksena
    x=t+.012; on=True; hz=12.5; taivuta(w,t-.002,0)
    while x<t+d-.03: taivuta(w,x,up if on else 0); x+=.5/hz; on=not on
    taivuta(w,min(x,t+d-.01),0)
Y.kirjoita('osa.mid',T(LOPPU)+m.get('haent',3.5))
open('osa.mid.cfg','w').write(open(__file__.replace('vuodenajat/sovitus.py','verdi-dies-irae/rummut.cfg')).read())
print(OSA,'%.0f s'%T(LOPPU),len(NUOT),'nuottia',len(ks),'soitinta',len(paat),'kanavaa',len(SAEKEET),'säettä; riidat',RIITA[:12],len(RIITA))
