# Dvořák: sinfonia nro 9 e-molli op. 95 "Uudesta maailmasta", midisidiousin fantasy-pankille (vain soittimet).
#   python3 sovitus.py nuotit.json OSA [soittimet]    OSA = A, L, S tai F; nuotit.json tulee pura.py:stä
# Kaikki sävelet ovat partituurista. Dynamiikka kulkee ilmaisuohjaimessa (CC11), joten kiilat kuuluvat myös pitkien äänten sisällä.
import sys,json,re,bisect
from apu import Yhtye
OSA=sys.argv[2]; VAIN=sys.argv[3].split(',') if len(sys.argv)>3 else None
R=json.load(open(sys.argv[1]))[OSA]; N=R['N']; X=R['T']; ALKU=1.
NUM=dict(rebec=41,fiideli=42,gamba=43,bassogamba=44,gambat=49,traverso=74,luuhuilu=78,skalmeija=69,pommeri=70,krumm=72,dulciaani=71,torvi=61,busine=57,sackbut=58,serpentti=59,harppu=47,teorbi=33,nakkarat=48,sota=117)
MIT={41:-30.7,42:-30.7,43:-30.3,44:-29,49:-32.6,74:-25.6,78:-25.7,69:-25.9,70:-25.8,72:-26,71:-25.4,61:-25.7,57:-24.4,58:-25,59:-26,33:-28.1,47:-37.1}
# ryhmä: soittajat, soitin, taso dB, paikka
RY=dict(fl=('fl1 fl2','traverso',-30,80),ob=('ob1 ob2','skalmeija',-33,72),eh=('','pommeri',-25.5,58),cl=('cl1 cl2','krumm',-32.5,54),fg=('fg1 fg2','dulciaani',-32,60),cor=('cor1 cor2 cor3 cor4','torvi',-30,38),
 tr=('tr1 tr2','busine',-27,78),tb=('tb1 tb2 tb3','sackbut',-31,88),tuba=('tuba','serpentti',-31,84),v1=('v1','rebec',-26.5,34),v2=('v2','fiideli',-30,48),va=('va','gamba',-31,76),vc=('vc','gamba',-29,92),cb=('cb','bassogamba',-29,66))
E={ # osakohtaiset muutokset, soittojärjestys (alkuperäisen partituurin iskuina) ja tempokäyrä [(isku, neljäsosaa minuutissa)]
'A':dict(jar=[(0,398),(406,949)],tempo=[(0,50),(84,54),(92,40),(92,138),(214,138),(226,130),(300,132),(334,128),(342,114),(384,122),(398,128),(406,132),(470,138),(592,140),(598,136),(652,136),(660,130),(764,130),(776,114),(826,120),(844,138),(870,146),(940,146),(949,132)]),
'L':dict(jar=[(0,505)],ry=dict(v1=('v1','gambat',-28.5,40),v2=('v2','fiideli',-32,52),vc=('vc','gamba',-30,88)),
 tempo=[(0,46),(16,46),(20,50),(130,50),(134,46),(170,50),(178,44),(178,63),(204,65),(210,54),(210,60),(248,58),(250,65),(300,67),(306,56),(350,56),(354,60),(380,66),(394,62),(398,46),(398,49),(424,48),(425,48),(425,22),(426,22),(426,48),(428,48),(428,22),(429,22),(429,48),(433,48),(433,20),(434,20),(434,46),(470,48),(474,38),(474,48),(490,46),(498,34),(500,34),(505,30)]),
'S':dict(jar=[(0,423),(423,573),(525,570),(573,576),(576,717),(576,717),(717,744),(0,423),(747,904)],
 tempo=[(0,238),(200,238),(201,204),(290,204),(294,238),(459,238),(520,214),(525,214),(744,214),(747,238),(890,238),(894,210),(904,200)]),
'F':dict(jar=[(0,1396)],tempo=[(0,118),(16,138),(30,156),(172,158),(260,156),(268,142),(364,146),(372,158),(560,158),(756,156),(840,152),(852,132),(902,126),(904,154),(990,152),(1000,136),(1080,136),(1096,156),(1270,158),(1280,150),(1294,96),(1296,150),(1302,146),(1304,96),(1318,84),(1320,158),(1376,154),(1384,136),(1388,110),(1388,52),(1396,52)])}[OSA]
RY.update(E.get('ry',{})); TRE=.082
# ---------------------------------------------------------------- aika
D=.0625; TA=[]; TS=[]; OT=[]; x=ALKU                        # osuuksittain: kumulatiivinen aika
def bpm(t):
    L=E['tempo']; i=bisect.bisect_right([a for a,_ in L],t)-1
    if i+1>=len(L): return L[-1][1]
    (a,p),(b,q)=L[i],L[i+1]; return p+(q-p)*(t-a)/(b-a) if b>a else q
for a,b in E['jar']:
    n=round((b-a)/D); C=[x]
    for i in range(n): x+=D*60/bpm(a+(i+.5)*D); C.append(x)
    OT.append((a,b,C))
def T(o,t):
    a,b,C=o; u=max(0,min(len(C)-1.0001,(t-a)/D)); i=int(u); return C[i]+(C[i+1]-C[i])*(u-i)
LOPPU=x
# ---------------------------------------------------------------- voimakkuus
V=dict(ppp=.27,pp=.35,p=.46,mp=.57,mf=.68,f=.82,ff=.96,fff=1.); ISKU={'fz':1.22,'sf':1.22,'sfz':1.25,'ffz':1.28,'fp':1.2,'fpp':1.2,'fzp':1.25}
def dynamiikka(k):
    M=sorted(((t,x) for t,x in X.get(k,[]) if re.match('DYN|CRESC|DIM',x)),key=lambda q:(q[0],not q[1].endswith(' 1')))
    if OSA=='L' and k=='cb': M.append((500,'DYN ppp'))
    P=[(-1.,.6)]; auki=None
    def sulje(t,y=None):
        nonlocal auki
        if auki:
            a,s,v=auki; auki=None
            if y is None:                                  # seuraava merkki pian: siihen asti, muuten suhteessa
                y=next((V[x[4:]] for q,x in M if t<=q<=t+1.6 and x[4:] in V),None)
            if y is None or (y-v)*s<=0: y=max(.25,min(1.,v*(1.35 if s>0 else .72)))
            P.append((max(a+.01,t-.02),y))
    for t,x in M:
        w,_,z=x.partition(' ')
        if w=='DYN':
            if z in V: sulje(t,V[z]); P.append((t,V[z]))
            elif z in('fp','fzp'): sulje(t); P+=[(t,.82),(t+.5,V['p'])]
            elif z=='fpp': sulje(t); P+=[(t,.82),(t+.5,V['pp'])]
            elif 'procedure' in z: sulje(t); P.append((t,.9))
        elif z=='1': sulje(t)
        else: sulje(t); P.append((t,P[-1][1])); auki=(t,1 if w=='CRESC' else -1,P[-1][1])
    A=[a for a,_ in P]; KI=set()
    for i in range(len(P)-1):                               # kiilan alku: suora viiva seuraavaan pisteeseen
        if any(abs(t-P[i][0])<1e-6 and x.split()[0] in('CRESC','DIM') and x.endswith('-1') for t,x in M) or (P[i][1]==.82 and P[i+1][0]-P[i][0]==.5): KI.add(i)
    def f(t):
        i=bisect.bisect_right(A,t+.01)-1
        if i in KI and i+1<len(P): (a,u),(b,w)=P[i],P[i+1]; return u+(w-u)*min(1,max(0,(t-a)/(b-a))) if b>a else w
        return P[i][1]
    return f
# soolot esiin ja säestys taakse: (alku, loppu, ryhmät, dB)
NOSTO={'A':[(342,374,'fl',5),(776,810,'fl',5),(226,242,'fl ob',2)],'L':[(a,b,'v1 v2 va vc cb',-3) for a,b in((24,72),(134,154),(398,417))]+[(178,194,'fl ob',2)],
 'S':[],'F':[(36,68,'tr cor',1),(268,300,'cl',4),(268,332,'v1 v2 va',-1)]}[OSA]
def nosto(ry,t): return 10**(sum(d for a,b,g,d in NOSTO if a<=t<b and ry in g.split())/20)
# ---------------------------------------------------------------- stemmat
TAH={'A':lambda t:(t%4 if t<92 else t%2)==0,'L':lambda t:(t%4 if t<132 else (t-2)%4)==0,'S':lambda t:t%3==0,'F':lambda t:t%4==0}[OSA]
S=[]; ILM={}                                                # (ääni@ryhmä, alku, kesto, sävel, voima); ILM: ryhmä -> [(alku, loppu, isku alku, f, osuus)]
PH=[0]*12; KAIKKI=sorted((n[0],n[2]) for k,v in N.items() if k not in('timp','tri','piatti') for n in v)
KA=[a for a,_ in KAIKKI]
def ylasavel(p,t):                                          # trillin apusävel asteikosta
    w=[0]*12
    for q in KAIKKI[bisect.bisect_left(KA,t-10):bisect.bisect_right(KA,t+10)]: w[q[1]%12]+=1
    return p+(1 if w[(p+1)%12]>w[(p+2)%12] else 2)
TUTTI=[]
def lue(k,ry):
    f=dynamiikka(k); M={}; KA_=[]; TR=[]; auki=None; tra=None; tap=[(-1,'arco')]
    for t,x in sorted(X.get(k,[]),key=lambda q:q[0]):
        w,_,z=x.partition(' ')
        if w in('NUOTTI','TREM','MERKKI','DYN'): M.setdefault(round(t,2),[]).append((w,z))
        if w=='KAARI':
            if z=='1' and auki is not None: KA_.append((auki,t)); auki=None
            if z=='-1': auki=t
        if w=='TRILLI':
            if z=='1' and tra is not None: TR.append((tra,t)); tra=None
            if z=='-1': tra=t
        if 'pizz' in x or 'arco' in x: tap.append((t,'pizz' if 'pizz' in x else 'arco'))
    def lega(t): i=bisect.bisect_right(KA_,(t+.01,1e9))-1; return i>=0 and KA_[i][0]-.01<=t<KA_[i][1]-.01
    def trilli(t): return next((b for a,b in TR if a-.01<=t<b-.01),None)
    for t,d,p,v0 in N[k]:
        m=M.get(round(t,2),[]); a={z for w,z in m if w=='MERKKI'}; dy=[z for w,z in m if w=='DYN']; tr=next((int(z) for w,z in m if w=='TREM'),0)
        g=max([1]+[ISKU.get(z,1) for z in dy]+[1.14]*('accent' in a)+[1.2]*('marcato' in a or 'staccatissimo' in a)); g=min(1.3,g)
        g*=1 if TAH(round(t,3)) else .96 if abs(t-round(t))<.01 else .9
        z=max(q[1] for q in m if q[0]=='NUOTTI') if any(q[0]=='NUOTTI' for q in m) else None
        L=None
        if z:
            lg,do,_=map(int,z.split()); L=4/2**lg*(2-.5**do)
            if abs(d/L-2/3)<.03 or abs(d/L-1/3)<.02: L*=2/3; sk=2/3
            else: sk=1
        w=ry
        if ry in('v1','v2','va','vc','cb') and tap[bisect.bisect_right(tap,(t+.3,'z'))-1][1]=='pizz' and not tr: w='pizzb' if ry=='cb' or OSA=='A' else 'pizz'
        yield t,d,p,g,f,tr,sk if L else 1,L or d,a,trilli(t),lega(t),w
def lisaa(ry,k):
    soitin=None
    for t,d,p,g,f,tr,sk,L,a,ti,le,w in list(lue(k,ry)):
        for o in OT:
            if not o[0]<=t<o[1]-1e-6: continue
            loppu=min(t+d,o[1]) if o is not OT[-1] else t+d; s=T(o,t); e=T(o,loppu)-s; ry2=w
            if k=='ob2' and OSA=='L' and EH(t): ry2='eh'
            if w[:4]=='pizz': S.append((w,s,max(e,.35),p,g*f(t)*100)); continue
            v=92*g; K=ry2; ILM.setdefault(K,[]).append((s,s+e,t,loppu,lambda u,f=f,q=nosto(K,t):f(u)*q,o))
            if tr:
                D_=min(max(L,d),o[1]-t) if d<=L+.05 else d; e=T(o,t+D_)-s; h=4/tr*sk; m=max(1,round(D_/h)); 
                if e/m<.07: m=max(1,round(e/TRE))
                for i in range(m): S.append((K,s+i*e/m,e/m*.97,p,v*(1 if i==0 else .92 if i%2==0 else .8)))
            elif (ti or 'trill' in a) and e>.2:
                y=ylasavel(p,t); e=T(o,min(ti,t+max(L,d)) if ti else loppu)-s; m=max(3,round(e/.074)); m+=1-m%2
                for i in range(m): S.append((K,s+i*e/m,e/m,p if i%2==0 else y,v*(1 if i==0 else .86)))
            elif 'prall' in a and e>.12:
                y=ylasavel(p,t); h=min(.06,e/4); S.extend([(K,s,h,p,v),(K,s+h,h,y,v*.95),(K,s+2*h,e-2*h,p,v*.95)])
            else: S.append((K,s,e*(1.0 if le else .93) if e>.12 else e*.97,p,v))
EHV=[(24,74),(138,154),(398,417)]                            # englannintorven jaksot (Largo, 2. oboen stemma)
def EH(t): return any(a<=t<b for a,b in EHV)
for ry,(kk,*_) in RY.items():
    for k in kk.split():
        if k in N: lisaa(ry,k)
# lyömäsoittimet
RUM=[]
if 'timp' in N:
    f=dynamiikka('timp')
    for t,d,p,g,_,tr,sk,L,a,ti,le,w in lue('timp','timp'):
        for o in OT:
            if not o[0]<=t<o[1]-1e-6: continue
            s=T(o,t); lo=min(ti or t+max(L,d),o[1]); e=T(o,lo)-s
            if tr or ti:
                h=4/tr*sk if tr else 0; m=max(1,round((lo-t)/h)) if h else 0
                if not m or e/m<.07: m=max(1,round(e/.078))
                for i in range(m): u=t+(lo-t)*i/m; S.append(('nakkarat',s+(T(o,u)-s),.3,p,112*f(u)*(g if i==0 else .86 if i%2==0 else .74)))
            else: S.append(('nakkarat',s,.45,p,118*f(t)*g))
            if f(t)*g>.93 and not tr: S.append(('sota',s,1.2,38,78*f(t)*g))
for k,no in (('tri',81),('piatti',49)):
    if k in N:
        for t,d,p,g,f,tr,sk,L,a,ti,le,w in lue(k,k):
            for o in OT:
                if not o[0]<=t<o[1]-1e-6: continue
                s=T(o,t); e=T(o,min(t+max(L,d),o[1]))-s
                if tr:
                    m=max(1,round(e/.085))
                    for i in range(m): RUM.append((s+i*e/m,no,85*f(t)*(1 if i==0 else .7)))
                else: RUM.append((s,no,(85 if k=='tri' else 95)*f(t)*g))
# ---------------------------------------------------------------- MIDI
def cc(w):
    if w in('pizz','pizzb'): i,d,pa=('harppu',-31.5,52) if w=='pizz' else ('teorbi',-31.5,66)
    elif w=='nakkarat': return (48,84,60)
    elif w=='sota': return (117,84,64)
    else: _,i,d,pa=RY[w]
    return (NUM[i],int(max(1,min(127,100*10**((d-MIT[NUM[i]])/20)*1.0))),pa)
if VAIN: S=[n for n in S if n[0] in VAIN]; RUM=[] if 'rummut' not in VAIN else RUM
S.sort(key=lambda x:x[1]); seur={}; Z=[]; VAL={}
for w,t,d,p,v in reversed(S):                                # sama sävel uudestaan: edellinen loppuu ensin; unisono vahvistaa
    u=seur.get((w,p))
    if u is not None and Z[u][1]-t<.025: Z[u][4]=max(Z[u][4],v)*1.1; Z[u][2]=max(Z[u][2],d); continue
    if u is not None: d=min(d,Z[u][1]-t-.008)
    seur[w,p]=len(Z); Z.append([w,t,max(d,.03),p,v])
Z=Z[::-1]
for w,t,d,*_ in Z: VAL.setdefault(w,[]).append((t,t+d))
KAN={w:w for w in VAL}; paat=sorted(VAL,key=lambda w:-len(VAL[w]))
def lim(a,b):
    B=sorted(VAL[b]); A=[x for x,_ in B]
    return any(any(u<y+.3 and x<z+.3 for u,z in B[max(0,bisect.bisect_left(A,x)-12):bisect.bisect_right(A,y+.3)]) for x,y in VAL[a])
while len(paat)>15:
    for w in reversed(paat):
        k=next((x for x in paat if x!=w and not any(lim(a,b) for a in KAN if KAN[a]==x for b in KAN if KAN[b]==w)),None)
        if k: KAN={a:k if b==w else b for a,b in KAN.items()}; paat.remove(w); break
    else: sys.exit('liikaa soittimia %s'%paat)
Y=Yhtye({w:cc(w) for w in paat},95); nyt={w:w for w in paat}
for w,t,d,p,v in Z:
    k=KAN[w]
    if nyt[k]!=w: c=Y.ch[k]; a,b,q=cc(w); nyt[k]=w; Y.ev[k]+=[(int(t*1000)-9,bytes(x)) for x in((0xC0|c,a-1),(0xB0|c,7,b),(0xB0|c,10,q),(0xB0|c,11,127))]
    Y.n(k,t,d,p,v)
for w,L in ILM.items():                                      # ilmaisu: soivien äänten merkitty voimakkuus 40 ms välein
    if w not in KAN: continue
    k=KAN[w]; c=Y.ch[k]; P={}
    for s,e,t,lo,f,o in L:
        n=max(1,int((e-s)/.04))
        for i in range(n+1):
            x=s+(e-s)*i/n if i<n else e-.005; q=round(x/.04) if i else round(s/.04)
            P[q]=max(P.get(q,0),f(t+(lo-t)*i/n))
    ed=None
    for q in sorted(P):
        y=int(max(6,min(127,127*P[q])))
        if y==ed: continue
        m=1 if ed is None else max(1,min(12,abs(y-ed)//4+1))   # iso hyppy liukuu 3 ms:n askelin, ettei soiva ääni naksahda
        for i in range(m): Y.ev[k].append((int(q*40)-(24 if ed is None else 0)-3*(m-1-i),bytes((0xB0|c,11,int(y if ed is None else ed+(y-ed)*(i+1)/m)))))
        ed=y
if RUM:
    e=Y.ev.setdefault('rummut',[(0,bytes((0xB9,7,100)))])
    for t,no,v in RUM: e+=[(int(t*1000),bytes((0x99,no,max(1,min(127,int(v)))))),(int(t*1000)+60,bytes((0x89,no,0)))]
for e in Y.ev.values(): e[:]=[(max(0,a),b) for a,b in e]
assert LOPPU+4<600, LOPPU
Y.kirjoita('osa.mid',LOPPU+4); open('osa.mid.cfg','w').write(open(__file__.replace('uusimaailma/sovitus.py','verdi-dies-irae/rummut.cfg')).read())
json.dump([[a,b,C[::16]] for a,b,C in OT],open('aika.json','w'))
print(OSA,'%.0f s'%LOPPU,len(Z),'nuottia',len(VAL),'soitinta',len(paat),'kanavaa')
