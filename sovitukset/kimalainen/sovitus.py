# Rimski-Korsakov: Kimalaisen lento fantasy-pankin orkesterille, ilman laulua.   python3 sovitus.py nuotit.json
# Rinnakkaisversio: python3 sovitus.py nuotit.json chiptune [ruutua/kuudestoistaosa, oletus 4]  (chiptune-pankki, ruututila 50 Hz, ei kaikua; asetukset chiptune.py)
# Teknoversio: python3 sovitus.py nuotit.json tekno [ruutua/kuudestoistaosa, oletus 5]  (asetukset ja muoto tekno.py)
# Kimalainen (rooli 0, soittimen perässä @m) lentää panoroinnilla vasemmalta oikealle; muut istuvat paikoillaan.
import math
import sys,json,re,bisect
from apu import Yhtye
NN=[[n[0],n[1],n[2],n[3],n[4],0,0] for n in json.load(open(sys.argv[1]))]; LOPPU=max(n[0]+n[1] for n in NN); HANTA=4; OSA='Kimalaisen lento'; MUOTO=(sys.argv[2:] or ['osat'])[0]; CHIP=MUOTO!='osat'; CFG=''; OHJ=[]; ASET=open(__file__.replace('sovitus.py',MUOTO+'.py')).read()
NUM=dict(rebec=41,fiideli=42,gamba=43,bassogamba=44,psalttari=46,harppu=47,luut=14,dulcimer=1,teorbi=33,traverso=74,skalmeija=69,krumm=72,busine=57,sackbut=58,
 positiivi=18,portatiivi=17,blockwerk=20,lasi=11,kello=15,nakkarat=48,sota=117,nahka=118)
MIT={41:-30.9,42:-31.1,43:-31.9,44:-33.5,46:-41.6,47:-36.3,14:-38.3,1:-28.1,33:-30.3,74:-26.1,69:-30,72:-26.4,57:-24.7,58:-26.5,18:-26.3,17:-24.1,20:-27,11:-32.9}
#           taso dB, paikka
TASO=dict(rebec=(-29.5,42),fiideli=(-31.5,54),gamba=(-31,80),bassogamba=(-31,66),teorbi=(-31,60),psalttari=(-39.5,34),harppu=(-34,50),luut=(-39,88),dulcimer=(-34,58),
 traverso=(-31,82),skalmeija=(-31,74),krumm=(-34,48),busine=(-31,46),sackbut=(-31,86),positiivi=(-35,64),portatiivi=(-34,56),blockwerk=(-32.5,64),lasi=(-35,76))
LY=dict(sota=(92,64),nahka=(78,64),nakkarat=(100,56),kello=(96,64))
def cc(w):
    i,_,k=w.partition('@')
    if k=='ly': return (NUM[i],)+LY[i]
    d,pa=TASO[i]; d+=4 if k=='m' else -2.5; return (NUM[i],int(max(1,min(127,100*10**((d-MIT[NUM[i]])/20)))),pa)
NAPP=('harppu','lasi','psalttari','dulcimer','teorbi','luut')
exec(ASET.split('# ==== LYOMAT')[0])
# ---------------------------------------------------------------- aika: tempot osat.py:stä, fermaatit venyttävät säveltä sekunteina
FERM=sorted({(n[0],n[1]) for n in NN if 'fermata' in n[3]}); Q=[]
KOHDAT=sorted({t for t,_ in TEMPO}|{t for t,d in FERM}|{t+d for t,d in FERM})
for t in KOHDAT:
    q=[v for x,v in TEMPO if x<=t+1e-6][-1]; f=[d for x,d in FERM if abs(x-t)<1e-6]
    if f: d=max(f); q=d*60/(d*60/q+(.8 if d<1.5 else 1.2))
    Q.append((t,q))
Q.append((LOPPU,60)); T0=[.4]
for (a,q),(b,_) in zip(Q,Q[1:]): T0.append(T0[-1]+(b-a)*60/q)
QA=[a for a,_ in Q]
def T(t): i=max(0,bisect.bisect_right(QA,t+1e-9)-1); return T0[i]+(t-QA[i])*60/Q[i][1]
# ---------------------------------------------------------------- voimakkuus
def dyn(t):                                                # DY = (isku, voima[, 'r']): r liukuu seuraavaan arvoon
    i=bisect.bisect_right([d[0] for d in DY],t+.02)-1; d=DY[i]
    return d[1]+(DY[i+1][1]-d[1])*(t-d[0])/(DY[i+1][0]-d[0]) if len(d)>2 else d[1]
# ---------------------------------------------------------------- soitto
S=[]; TAIV=[]; RYHMA={}
for n in NN: RYHMA.setdefault((round(n[0],3),n[4]),[]).append(n[2])
BT=[2*i for i in range(400)]
for n in NN:
    t,d,p,a,st,vo,g=n; s=T(t); e=T(t+d)-s; f=dyn(t); x=t-BT[max(0,bisect.bisect_right(BT,t+.01)-1)]
    if st==0: f=1.1*f**.5                                    # kimalainen erottuu myös hiljaisissa kohdissa
    v=100*f*(1 if x<.02 else .95 if abs(x-round(x))<.02 else .88)
    G=RYHMA[round(t,3),st]; ryh=sorted(G)
    L=next(r for r in reversed(SOIT) if r[0]<=t+.01)[1+st]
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
        z=e*(.5 if 'stacc' in a else .3 if 'stacciss' in a else 1.02 if e<.25 else .96); 
        if i in NAPP and 'stacc' not in a: z=max(z,.25)
        if i=='arp': z=max(z,.16)                            # lyhytkin sointu ehtii kiertää
        w=i+('@m' if st==0 else '@')
        if 'prall' in a:                                     # mordentti alaspäin
            for y,x in ((0,0),(-2,.075),(0,.15)): S.append((w,s+x,.075 if x<.1 else max(.1,z-.15),p+y,v*gain))
            continue
        S.append((w,s,z,p,v*gain))
        if 'trill' in a and i not in NAPP: TAIV.append((w,s,e*.94,2))
def lyo(w,x,p,v,d=.4): S.append((w+'@ly',x,d,p,v*.72))
def lento(x):                                              # kimalaisen paikka 6..122, kuivana kapeampi
    return int(64+(42 if CHIP else 58)*math.sin(x*1.15+1.7*math.sin(x*.43))*(.75+.25*math.sin(x*.29)))
def pam(t,v=1.,p=38): lyo('sota',T(t),p,100*dyn(t)*v,1.6)
def jyrina(a,b,v0,v1,p=43):
    x=T(a); k=0
    while x<T(b): lyo('nakkarat',x,p,(v0+(v1-v0)*(x-T(a))/(T(b)-T(a)))*(1 if k%2==0 else .8),.3); x+=.082; k+=1
exec(ASET.split('# ==== LYOMAT')[1])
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
    if CHIP: Y.r.randint=lambda a,b:0                        # ruutujen tahdissa, ei inhimillistä huojuntaa
    if 'sarja@ly' in paat: Y.ch['sarja@ly']=9; Y.ev['sarja@ly']=[(0,bytes((0xC9,0))),(0,bytes((0xB9,7,LY['sarja'][0])))]
    nyt={w:w for w in paat}
    for w,t,o,x in OHJ:                                      # ohjaimet: 7 = osuus soittimen tasosta, 11 = ilmaisu (suodatin)
        if w in paat: Y.ev[w].append((int(t*1000),bytes((0xB0|Y.ch[w],o,int(max(0,min(127,x*(cc(w)[1] if o==7 else 127))))))))
    for w,t,d,p,v in Z:
        k=KAN[w]
        if nyt[k]!=w: c=Y.ch[k]; a,b,q=cc(w); nyt[k]=w; Y.ev[k]+=[(int(t*1000)-8,bytes(x)) for x in((0xC0|c,a-1),(0xB0|c,7,b),(0xB0|c,10,q))]
        while p<24: p+=12
        if w.endswith('@m'): Y.ev[k].append((int(t*1000)-3,bytes((0xB0|Y.ch[k],10,lento(t)))))
        Y.n(k,t,d,p,v)
    for w,t,d,up in TAIV:
        if w not in KAN: continue
        k=KAN[w]; x=t+.012; on=True
        def tv(x,st): y=max(0,min(16383,int(8192+8191*st/2))); Y.ev[k].append((int(x*1000),bytes((0xE0|Y.ch[k],y&127,y>>7))))
        while x<t+d-.03: tv(x,up if on else 0); x+=.04; on=not on
        tv(min(x,t+d-.01),0)
    Y.kirjoita(f+'.mid',T(LOPPU)+HANTA)
    open(f+'.mid.cfg','w').write(CFG if CHIP else open(__file__.replace('kimalainen/sovitus.py','verdi-dies-irae/rummut.cfg')).read())
    print(f,len(Z),'nuottia',len(VAL),'soitinta',len(paat),'kanavaa')
kirjoita('osa',S)
print(OSA,'%.0f s'%T(LOPPU))
