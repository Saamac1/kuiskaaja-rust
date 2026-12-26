# Debussy: Nocturnes (Nuages, Fêtes, Sirènes), midisidiousin fantasy-pankille ja luurankokuorolle.
#   python3 sovitus.py nuotit.json OSA [soittimet]    OSA = N, F tai S
# Kaikki sävelet ovat partituurista. Kuoro (8 sopraanoa, 8 mezzoa, sanaton) on vain Sirènes-osassa, kuten alkuperäisessä.
import sys,json,bisect,random,os
from apu import Yhtye,kuoro
OSA=sys.argv[2]; VAIN=sys.argv[3].split(',') if len(sys.argv)>3 else None
J=json.load(open(sys.argv[1])); N=J['N'][OSA]; DY=J['DY'][OSA]; AL={int(k[1:]):v for k,v in J['ALKU'].items() if k[0]==OSA}
TL=max(AL); TA_=[AL[t] for t in sorted(AL)]; tahti=lambda t:bisect.bisect_right(TA_,t+.01)
def isku(b): i=int(b); return AL[i]+(b-i)*(AL.get(i+1,AL[i]+4)-AL[i])          # 12.5 = tahdin 12 puoliväli
NUM=dict(rebec=41,fiideli=42,gamba=43,bassogamba=44,traverso=74,skalmeija=69,pommeri=70,krumm=72,dulciaani=71,torvi=61,busine=57,sackbut=58,serpentti=59,harppu=47,teorbi=33,nakkarat=48)
MIT={41:-30.7,42:-30.7,43:-30.3,44:-29,74:-25.6,69:-25.9,70:-25.8,72:-26,71:-25.4,61:-25.7,57:-24.4,58:-25,59:-26,33:-28.1,47:-37.1}
# ryhmä: viivastot, soitin, taso dB, paikka
RY=dict(fl=('fl fl3 picc','traverso',-27.5,80),ob=('ob','skalmeija',-30.5,72),eh=('eh','pommeri',-25,58),cl=('clB clA cl1B cl2B','krumm',-30,54),fg=('fg fg3','dulciaani',-30,60),
 cor=('cor12 cor34 cor1 cor2 cor3 cor4','torvi',-28.5,38),tp=('tp12 tp3 tp1 tp23','busine',-28,78),tb=('tb12 tb3','sackbut',-30,88),tuba=('','serpentti',-30,84),
 v1=('v1 v1a v1b v1s','rebec',-28.5,34),v2=('v2 v2a v2b','fiideli',-29.5,48),va=('va vaa vab vas','gamba',-30,76),vc=('vc vca vcb vcs','gamba',-28.5,92),cb=('cb','bassogamba',-27.5,66),
 h=('h1 h1b h2 h2b','harppu',-29,24),pizzb=('','teorbi',-31,68),timp=('timp','nakkarat',0,60))
RYH={k:r for r,(kk,*_) in RY.items() for k in kk.split()}
E={
'N':dict(tempo=[(1,86),(27,86),(29,90),(32,84),(42,90),(43,84),(61,80),(63.9,76),(64,98),(78,94),(79.9,80),(80,84),(92,78),(94,68),(97.9,64),(98,58),(101,52),(102.9,44)],
  ramp=[(27,0,28.95,5),(39,0,41.95,5),(29.5,0,30.9,-5),(92,0,102,-3)],
  nosto=[(5,28,'eh',2),(33,42,'eh',2),(64,79.9,'fl',2),(64,79.9,'h',3),(1,14,'cl fg',2),(21,29,'eh',2),(43,53,'eh',2)],
  pizz={'cb':[(15,18),(70.2,71),(98,103)],'v2a':[(43,47)],'vaa':[(43,53),(101,103)],'vab':[(47,53),(101,103)],'vca':[(43,53),(99,103)],'vcb':[(43,47),(99,103)],'v1a':[(47,53),(99,103)],'v1b':[(47,53),(99,103)]}),
'F':dict(tempo=[(1,156),(22.9,158),(23,76),(25.9,76),(26,158),(27,163),(115.9,166),(116,76),(155,80),(173.9,82),(174,156),(194,162),(200,174),(207.9,170),(208,166),(251,162),(252,136),(265.9,126),(266,148),(270,142),(276,126),(279,104),(279.9,96)],
  ramp=[(4,0,7.9,2),(19,0,22.9,8),(66,0,69.9,3),(74,0,79.9,4),(94,0,97.9,7),(102,0,109.9,6),(183,0,189.9,4),(191,0,199.9,4),(203,0,207.9,-9),(220,0,223.9,5),(229.5,0,233,-5),(266,0,279,-4)],
  taso=[(116,.27),(124,.33),(132,.42),(140,.5),(148,.62),(156,.84)],
  nosto=[(3,17,'cl eh ob fl',2),(124,140,'tp',5),(116,156,'h timp',1),(140,156,'v1 v2 va vc',-2),(156,174,'tp tb',2),(156,170,'v1 v2 va',-1),(174,190,'fl ob eh cl',1)],
  pizz={'vc':[(9,9),(27,28.99),(46,52),(55,56.6),(90,91),(100,101.8),(208,240),(276,280)],'cb':[(46,60.3),(63,70),(83,94),(116,170.3),(208,240.2),(276,280)],'vcb':[(118,156)],'vca':[(140,156)],
   'v1':[(27,28.99),(34,35),(98,106),(140,156),(252,266)],'v2':[(27,28.99),(34,35),(44,50),(98,101.8),(140,156),(252,266)],'va':[(27,28.99),(34,35),(46,50),(98,101.8),(140,156),(233.5,236),(252,266)]}),
'S':dict(tempo=[(1,63),(9,64),(26,66),(38,68),(50,68),(52,66),(54.9,54),(55.9,54),(56,60),(71,60),(79,76),(80,78),(81.9,80),(82,58),(83,62),(86.9,64),(87,68),(100,66),(101,60),(110,66),(128,65),(130.9,56),(131,55),(140,52),(144,48),(146.9,44)],
  ramp=[(14.5,0,14.95,4),(19,0,19.95,5),(43,0,43.95,4),(47.5,0,49.95,3),(72,0,75.9,3),(80,0,81.95,6),(82.5,0,86.9,-4),(95,0,98.95,4),(131,0,146,-7)],
  nosto=[(1,42,'h',3),(1,26,'cor eh',2),(56,101,'v1 v2 va vc cb',-2),(26,38,'v1 v2 va vc',-2),(111,119,'h',4),(111,119,'v1 v2 va vc',-2),(131,146,'eh cor',2)],
  pizz={'va':[(3.25,8.3),(15.2,17),(38,40)],'v2':[(15.2,18.3),(38,40),(103,107)],'v1':[(38,40)],'vca':[(38,40),(46,48),(107.5,111)],'vcb':[(38,40),(87,89),(91,93),(107.5,111)],'vc':[(46,48)],'cb':[(20,28),(28,42),(46,48),(50.5,53.8),(87,89),(91,93),(121,129)],
   'v2a':[(127,131)],'v2b':[(127,131)],'vaa':[(46,48),(101.4,107)],'vab':[(46,48),(101.4,107)]})}[OSA]
if OSA=='S':                                                  # tahdit 40-41: pizzicato vain iskujen 2 ja 4 viimeisillä kolmasosilla
    for k in 'v1a v1b v2a v2b vaa vab vca vcb'.split(): E['pizz'].setdefault(k,[]).extend((t+x/4,t+x/4+.1) for t in(40,41) for x in(1.6,3.6))
TRE=.082
# ---------------------------------------------------------------- aika
D=.0625; TE=[(isku(a),b) for a,b in E['tempo']]
def bpm(t):
    i=bisect.bisect_right([a for a,_ in TE],t)-1
    if i+1>=len(TE): return TE[-1][1]
    (a,p),(b,q)=TE[i],TE[i+1]; return p+(q-p)*(t-a)/(b-a) if b>a else q
C=[1.]; KO=AL[TL]
for i in range(int(KO/D)+1): C.append(C[-1]+D*60/bpm((i+.5)*D))
def T(t): u=max(0,min(len(C)-1.0001,t/D)); i=int(u); return C[i]+(C[i+1]-C[i])*(u-i)
LOPPU=T(KO)
# ---------------------------------------------------------------- voimakkuus: oma merkki, soitinryhmän merkki tai lähitahtien mediaani
V=dict(pppp=.24,ppp=.28,pp=.36,p=.47,mp=.57,mf=.68,f=.82,ff=.96,fff=1.); ISKU={'sf':1.2,'sfz':1.24,'fz':1.2,'fp':1.16,'rf':1.15,'rfz':1.15}
YH=sorted((t,V[z]) for L in DY.values() for t,z in L if z in V); YA=[a for a,_ in YH]
RM={}
for k,L in DY.items():
    for t,z in L:
        if z in V and k in RYH: RM.setdefault(RYH[k],[]).append((t,V[z]))
for L in RM.values(): L.sort()
def viime(L,t):
    i=bisect.bisect_right(L,(t+.6,9))-1; return L[i] if i>=0 else (-1e9,.4)
RP=[(isku(a),u,isku(b),w) for a,u,b,w in E['ramp']]; TS=[(isku(a),v) for a,v in E.get('taso',[])]
def ramppi(t): return sum(u+(w-u)*(t-a)/(b-a) for a,u,b,w in RP if a<=t<b)
def dynamiikka(k):
    ry=RYH[k]; O=sorted((t,V[z]) for t,z in DY.get(k,[]) if z in V)
    def f(t):
        if TS and TS[0][0]-.01<=t<TS[-1][0]-.01:
            i=bisect.bisect_right([a for a,_ in TS],t+.01)-1; (a,p),(b,q)=TS[i],TS[i+1]; return p+(q-p)*(t-a)/(b-a)
        L=8*(AL[2]-AL[1]); a,x=viime(O,t)
        if t-a>L: a,x=viime(RM.get(ry,[]),t)
        if t-a>L:
            j=bisect.bisect_right(YA,t+.6); m=sorted(v for _,v in YH[max(0,j-9):j]); x=m[len(m)//2] if m else .4
        return max(.2,min(1.05,x*10**(ramppi(t)/20)))
    return f
def nosto(ry,t): b=tahti(t); return 10**(sum(d for x,y,g,d in E['nosto'] if isku(x)-.01<=t<isku(y)-.01 and ry in g.split())/20)
# ---------------------------------------------------------------- stemmat
S=[]; ILM={}; KAIKKI=sorted((e[0],e[2]) for k,L in N.items() if k!='timp' for e in L if e[3]!='G'); KA=[a for a,_ in KAIKKI]
def ylasavel(p,t):
    w=[0]*12
    for q in KAIKKI[bisect.bisect_left(KA,t-6):bisect.bisect_right(KA,t+6)]: w[q[1]%12]+=1
    return p+(1 if w[(p+1)%12]>w[(p+2)%12] else 2)
def lisaa(k):
    ry=RYH[k]; f=dynamiikka(k); L=N[k]; sf={round(t*2):ISKU[z] for t,z in DY.get(k,[]) if z in ISKU}; PZ=[(isku(a),isku(b)) for a,b in E['pizz'].get(k,[])+(E['pizz'].get(k[:2],[]) if len(k)>2 and k[0]=='v' else [])]
    lega=0
    for e in L:
        t,d,p,art,gr=e[:5]
        if art=='G':
            n=len(gr)
            for i,ch in enumerate(gr):
                for p in ch: S.append((ry,T(t)-.075*(n-i),.075,p,78 if ry!='h' else 78*f(t)))
            continue
        s=T(t); e_=T(t+d)-s; g=min(1.3,sf.get(round(t*2),1)*(1.14 if 'accent' in art else 1)); 
        if e[5]>0: lega=1
        elif e[5]<0: lega=0
        w=ry
        if k=='tb3' and p<=43: w='tuba'
        if ry in('v1','v2','va','vc','cb') and any(a-.02<=t<b-.02 for a,b in PZ) and 'tremolo' not in art: w='pizzb' if ry=='cb' or p<43 else 'h'
        if w=='timp':
            z=112*f(t)*g*nosto(ry,t); r='tremolo' in art or 'trill' in art or 'vuoro' in art
            if r:
                m=max(2,round(e_/.08)); o=int(art[-1]) if 'vuoro' in art else None
                for i in range(m):
                    if o is None or i%2==o: u=t+d*i/m; S.append((w,s+e_*i/m,.3,p,95*f(u)*(g if i==0 else .9 if i%2==0 else .78)))
            else: S.append((w,s,.45,p,z))
            continue
        if w in('h','pizzb'):
            z=100*f(t)*g*nosto('h' if ry=='h' else ry,t)*(1.12 if ry=='h' else .8); S.append((w,s,max(e_,.5 if ry=='h' else .35),p,z)); continue
        v=92*g; ILM.setdefault(w,[]).append((s,s+e_,t,t+d,lambda u,f=f,q=nosto(ry,t):f(u)*q))
        if 'vuoro' in art:
            o=int(art[-1]); m=max(2,round(e_/TRE)); m+=m%2
            for i in range(o,m,2): S.append((w,s+i*e_/m,e_/m*1.15,p,v*(1 if i<2 else .88)))
        elif 'tremolo' in art:
            m=max(1,round(e_/TRE))
            for i in range(m): S.append((w,s+i*e_/m,e_/m*.97,p,v*(1 if i==0 else .92 if i%2==0 else .8)))
        elif ('trill' in art or 'turn' in art) and e_>.2:
            y=ylasavel(p,t); m=max(3,round(e_/.074)); m+=1-m%2
            for i in range(m): S.append((w,s+i*e_/m,e_/m,p if i%2==0 else y,v*(1 if i==0 else .86)))
        else:
            q=.55 if 'staccato' in art and 'tenuto' not in art else 1. if lega else .94
            S.append((w,s,max(.05,e_*q),p,v))
for k in N:
    if k in RYH: lisaa(k)
# ---------------------------------------------------------------- lyömäsoittimet (viivattomilta riveiltä): (tahti, iskut, soitin, voima[, etuheleet])
RUM=[]
def lyo(t,b,no,v,et=0):
    v*=.6 if v<.5 else .8 if no==49 else 1
    for i in range(et): RUM.append((T(AL[t]+b)-.055*(et-i),no,95*v*.55))
    RUM.append((T(AL[t]+b),no,95*v))
if OSA=='F':
    P,R_=49,38
    lyo(27,0,P,.8)
    for t in(156,158,160,162,164,166): lyo(t,0,P,.75)
    for t in(168,169): lyo(t,0,P,.75); lyo(t,1,P,.75)
    for t in(170,172): lyo(t,0,P,.95)
    a,b=T(AL[204]+1),T(AL[208]); m=round((b-a)/.09)
    for i in range(m): RUM.append((a+(b-a)*i/m,P,36*(1 if i<m/2 else 1-.75*(i-m/2)/(m/2))))
    for t in(208,209,214,215): lyo(t,4,P,.4); lyo(t,4,R_,.36,2)
    for i,t in enumerate((210,211,212,213,216,217,218,219)): x=.8 if i%4==0 else .47; lyo(t,1,P,x); lyo(t,1,R_,x,2)
    for t in(236,238,244,246): lyo(t,0,P,.36)
    lyo(278,0,P,.28)
    for t in range(154,174):
        x=.55+.27*(t-154)/2 if t<156 else .82 if t<170 else .96
        for b,g in((0,1),(.5,.8),(.667,.8),(.833,.85),(1,1.15),(1.375,.8),(1.5,1.15),(1.875,.85)): lyo(t,b,R_,x*g*.5)
    lyo(174,0,R_,.7)
    for t,x in((233,.45),(235,.45),(241,.36),(243,.36)): lyo(t,2,R_,x)
    for t,L in((266,(0,1,1.333,1.667,2,2.75)),(267,(0,.75,1,2,2.333,2.667)),(268,(0,.75,1,1.75,2))):
        for b in L: lyo(t,b,R_,.33 if (t,b) in((266,0),(267,1)) else .27)
# ---------------------------------------------------------------- MIDI
def cc(w):
    if w=='timp': return (48,84,60)
    _,i,d,pa=RY[w]; return (NUM[i],int(max(1,min(127,100*10**((d-MIT[NUM[i]])/20)))),pa)
if VAIN: S=[n for n in S if n[0] in VAIN]; RUM=[] if 'rummut' not in VAIN else RUM
S.sort(key=lambda x:x[1]); seur={}; Z=[]; VAL={}
for w,t,d,p,v in reversed(S):                                # sama sävel uudestaan: edellinen loppuu ensin; unisono vahvistaa
    u=seur.get((w,p))
    if u is not None and Z[u][1]-t<.025: Z[u][4]=max(Z[u][4],v)*1.08; Z[u][2]=max(Z[u][2],d); continue
    if u is not None: d=min(d,Z[u][1]-t-.008)
    seur[w,p]=len(Z); Z.append([w,t,max(d,.03),p,v])
Z=Z[::-1]
for w,t,d,*_ in Z: VAL.setdefault(w,[]).append((t,t+d))
KAN={w:w for w in VAL}; paat=sorted(VAL,key=lambda w:-len(VAL[w]))
def lim(a,b):
    B=sorted(VAL[b]); A=[x for x,_ in B]
    return any(any(u<y+.3 and x<z+.3 for u,z in B[max(0,bisect.bisect_left(A,x)-40):bisect.bisect_right(A,y+.3)]) for x,y in VAL[a])
while len(paat)>15:
    for w in reversed(paat):
        k=next((x for x in paat if x!=w and not any(lim(a,b) for a in KAN if KAN[a]==x for b in KAN if KAN[b]==w)),None)
        if k: KAN={a:k if b==w else b for a,b in KAN.items()}; paat.remove(w); break
    else:                                                    # viimeinen keino: tuuba soi pasuunoiden mukana, teorbin nuotit harppuun
        a,b=('tuba','tb') if 'tuba' in paat else ('pizzb','h'); print('yhdistetään',a,b); KAN={x:b if y==a else y for x,y in KAN.items()}; KAN[a]=b; paat.remove(a); Z=[[b if q[0]==a else q[0]]+q[1:] for q in Z]; VAL[b]+=VAL.pop(a); KAN.pop(a)
        if a in ILM: ILM.setdefault(b,[]).extend(ILM.pop(a))
Y=Yhtye({w:cc(w) for w in paat},95); nyt={w:w for w in paat}
for w,t,d,p,v in Z:
    k=KAN[w]
    if nyt[k]!=w: c=Y.ch[k]; a,b,q=cc(w); nyt[k]=w; Y.ev[k]+=[(int(t*1000)-9,bytes(x)) for x in((0xC0|c,a-1),(0xB0|c,7,b),(0xB0|c,10,q),(0xB0|c,11,127))]
    Y.n(k,t,d,p,v)
for w,L in ILM.items():                                      # ilmaisu: soivien äänten voimakkuus 40 ms välein
    if w not in KAN: continue
    k=KAN[w]; c=Y.ch[k]; P={}
    for s,e,t,lo,f in L:
        n=max(1,int((e-s)/.04))
        for i in range(n+1):
            x=s+(e-s)*i/n if i<n else e-.005; q=round(x/.04) if i else round(s/.04)
            P[q]=max(P.get(q,0),f(t+(lo-t)*i/n))
    ed=None
    for q in sorted(P):
        y=int(max(6,min(127,127*P[q])))
        if y==ed: continue
        m=1 if ed is None else max(1,min(12,abs(y-ed)//4+1))
        for i in range(m): Y.ev[k].append((int(q*40)-(24 if ed is None else 0)-3*(m-1-i),bytes((0xB0|c,11,int(y if ed is None else ed+(y-ed)*(i+1)/m)))))
        ed=y
if RUM:
    e=Y.ev.setdefault('rummut',[(0,bytes((0xB9,7,100)))])
    for t,no,v in RUM: e+=[(int(t*1000),bytes((0x99,no,max(1,min(127,int(v)))))),(int(t*1000)+60,bytes((0x89,no,0)))]
for e in Y.ev.values(): e[:]=[(max(0,a),b) for a,b in e]
assert LOPPU+4<600, LOPPU
Y.kirjoita('osa.mid',LOPPU+4); open('osa.mid.cfg','w').write(open(os.path.join(os.path.dirname(os.path.abspath(__import__('apu').__file__)),'verdi-dies-irae/rummut.cfg')).read())
json.dump([[t,T(AL[t])] for t in sorted(AL)],open('aika.json','w'))
print(OSA,'%.0f s'%LOPPU,len(Z),'nuottia',len(VAL),'soitinta',len(paat),'kanavaa')
# ---------------------------------------------------------------- kuoro
if OSA=='S':
    KD=[(isku(a),d) for a,d in((1,-6),(6,-4),(14,-4),(15,1),(19,-3),(20,1),(23,-3),(26,-3),(30,-4),(34,-4),(42,-3),(44,1),(46,-6),(48,-1),(50,2),(52,-1),(54,-5),(58,-3),(66,-2),(72,1),(74,1),(82,1),(87,-4),(95,-1),(99,1),(101,-8),(105,-3),(109,-3),(111,0),(115,-3),(119,-5),(131,-6),(133,-10),(139,-8),(142,-10),(146,-12))]
    def taso(t): i=bisect.bisect_right([a for a,_ in KD],t+.01)-1; return KD[max(0,i)][1]
    def suljettu(t): return any(isku(a)-.01<=t<isku(b)-.01 for a,b in((101,105),(133,135)))
    def linjat(k):                                           # ylin ja alin ääni
        g={}
        for t,d,p,*r in N.get(k,[]):
            if r[0]!='G': g.setdefault(round(t,3),[]).append((p,d,r[2]))
        U=[(t,)+max(L) for t,L in sorted(g.items())]; A=[(t,)+min(L) for t,L in sorted(g.items())]; return U,A
    LI={k:linjat(k) for k in('s1','s2','m1','m2')}
    def hiljaa(k,t,d): return not any(a<t+d-.01 and a+q>t+.01 for a,p,q,_ in LI[k][0])
    def osuus(a,b,ala):                                      # puolikuoro: oma viivasto, tai toisen viivaston ääni kun oma on tauolla
        o=list(LI[a][1 if ala else 0]); m=[x for x in LI[b][1 if ala else 0] if hiljaa(a,x[0],x[2])]; return sorted(o+m)
    # soolomaiset "2 tai 4 laulajaa" -kohdat lauletaan samalla väellä, mutta hiljempaa
    OS=[osuus('s1','s2',0),osuus('s2','s1',1),osuus('m1','m2',0),osuus('m2','m1',1)]
    LA=[]; r=random.Random(7)
    AANI={0:[(1.34,.7,-.62),(1.42,.9,-.42),(1.38,.8,-.75),(1.46,1.,-.25)],1:[(1.30,.8,-.52),(1.36,.9,-.15),(1.40,.7,-.35),(1.33,1.,-.68)],2:[(1.22,.8,.3),(1.26,.9,.5),(1.18,.8,.68),(1.28,1.,.18)],3:[(1.20,.8,.42),(1.15,.9,.75),(1.24,1.,.1),(1.17,.7,.58)]}
    for i,L in enumerate(OS):
        SA=[]; cur=[]
        for j,(t,p,d,sl) in enumerate(L):
            if cur:
                a=cur[-1]; vali=t-(a[0]+a[2]); pit=T(a[0]+a[2])-T(cur[0][0])
                if vali>.03 or suljettu(t)!=suljettu(a[0]) or (pit>6.5 and a[3]<0) or pit>13: SA.append(cur); cur=[]
                elif vali<-.02: cur[-1]=(a[0],a[1],t-a[0],a[3])
            cur.append((t,p,d,sl))
        if cur: SA.append(cur)
        for n,(fs,br,pan) in enumerate(AANI[i]):
            P=[]
            for q in SA:
                y='u' if suljettu(q[0][0]) else 'a'; z=[[(' ' if u==0 else '')+y,p,T(t+d)-T(t)] for u,(t,p,d,_) in enumerate(q)]; z[-1][2]=max(z[-1][2]*.6,z[-1][2]-.12-.03*n)
                P.append((T(q[0][0])+r.uniform(0,.035),taso(q[0][0]),[tuple(x) for x in z]))
            LA.append((('luuranko',fs,br,1.6,-1.5*(n%2),pan,round(r.uniform(-9,9),1),12*n),P))
    kuoro('kuoro.txt',LA); print('kuoro',len(LA),'laulajaa',sum(len(p) for _,p in LA),'säettä')
