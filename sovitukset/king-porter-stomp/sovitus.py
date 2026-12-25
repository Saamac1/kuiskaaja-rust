# King Porter Stomp (Jelly Roll Morton, nuotti 1925) big bandille. Sävelet: nuotti.py; vastaukset, soolot, kävelevä basso ja rummut omia.
import os,random,sys,subprocess
import midi
from nuotti import R as RH,L as LH,bar,K4,K5
random.seed(1925); U=random.uniform
BPM=186; S=midi.Song(BPM)
T1,T2,TB,CL,AS,TS,BS_,PN,GT,B2,KB,HM=1,2,3,4,5,6,7,8,9,12,11,13
for c,p,v,pan in((T1,57,118,70),(T2,57,102,80),(TB,58,110,88),(B2,58,100,94),(CL,72,112,50),(AS,66,112,42),(TS,67,114,34),(BS_,68,110,28),(PN,1,92,56),(GT,27,58,76),(KB,33,92,64),(HM,60,108,66)): S.prog(c,p,v,pan)
S.prog(10,33,88)
def sw(b):
    f=b%1; w=b-f
    if min(abs(f-1/3),abs(f-2/3))<.01: return b
    return w+(f*1.28 if f<=.5 else .64+(f-.5)*.72)
PC=dict(C=0,Db=1,D=2,Eb=3,E=4,F=5,Gb=6,G=7,Ab=8,A=9,Bb=10,B=11)
Q={'':(0,4,7,9),'7':(0,4,7,10),'m':(0,3,7,10),'m6':(0,3,7,9),'o':(0,3,6,9),'+7':(0,4,8,10)}
def ch(s):
    r=s[:2] if s[1:2]=='b' else s[:1]; return PC[r],[(PC[r]+i)%12 for i in Q[s[len(r):]]]
H={}
def hh(ns,s):
    x=s.split(); x=x*4 if len(x)==1 else [x[0],x[0],x[1],x[1]] if len(x)==2 else x
    for n in ns: H[n]=[ch(q) for q in x]
hh((1,2),'Ab Bo'); hh((3,4,9,10,12,28,29,35),'Eb7'); hh((5,13),'Ab Ab Ab Ebm'); hh((6,14,24),'F7'); hh((7,8,15,16),'Bbm6')
hh((11,),'Ab Ab Ab Bo'); hh((17,),'Db G7'); hh((18,),'Ab F7'); hh((19,),'Bb7 Eb7'); hh((20,),'Ab Ao Eb7 Eb7'); hh((21,34,36,38,39,40,41),'Ab')
hh((22,30,32),'Fm'); hh((23,31),'C7'); hh((25,),'Bbm Bbm Bbm Bo'); hh((26,),'Ab Ab Fm Fm'); hh((27,),'Bb7'); hh((33,),'Db Do'); hh((37,),'Ab G7 Ab Ab')
hh((42,44,46,50,52,54),'Gb Gbm6'); hh((43,45,51,53),'Db Db Db Db7'); hh((47,55),'Db Ao Bb7 Bb7'); hh((48,64,80),'Eb7'); hh((49,65,81),'Eb7 Eb7 Ab7 Db7'); hh((56,72),'Eb7 Ab7')
hh((57,73),'Db'); hh((58,60,62,66,68,70,74,76,78,82,84,86),'Gb Go'); hh((59,61,67,69),'Db Db Db+7 Db+7'); hh((75,77,83,85),'Db Db7'); hh((63,71),'Db Bbm'); hh((79,87),'Db Ao Bb7 Bb7')
hh((88,),'Eb7 Gbm6'); hh((89,),'Db Bb7 Ao Db'); hh((90,),'Eb7 Gbm6 Db Ab7'); hh((91,),'Db7')
def hu(): return U(-.012,.016)
ALA={T1:(55,84),T2:(54,79),TB:(41,70),B2:(40,67),CL:(50,91),AS:(49,81),TS:(44,76),BS_:(37,62),HM:(55,84),KB:(28,51)}
def nu(c,t,d,p,v,leg=.92):
    lo,hi=ALA.get(c,(0,127))
    while p>hi: p-=12
    while p<lo: p+=12
    a=sw(t); e=sw(t+d); S.n(c,a+hu(),max(.12,(e-a)*leg),p,v+U(-4,4))
def art(ev,i):            # pituus: neljäsosat ja iskun lopettavat nuotit lyhyiksi, juoksutus legato
    a,d,_=ev[i]; seur=i+1<len(ev) and ev[i+1][0]-(a+d)<.02
    return .97 if d<=.5 and seur else .5 if d<=.5 else .62 if d<=1 else .9
def kaari(ev,i,v):        # synkoopit painokkaasti
    a,d,_=ev[i]; return v+(9 if d>=.75 else 0)+(5 if a%1>.4 and d>=.75 else 0)-(6 if d<=.5 and a%1>.4 else 0)
def linja(c,t0,ev,v,tr=0,f=max):
    for i,(a,d,x) in enumerate(ev): nu(c,t0+a,d,f(x)+tr,kaari(ev,i,v),art(ev,i))
def alle(lead,har,k):     # sointusävelet melodian alle, vähintään terssi väliä ylimpään
    o=[];p=lead-3
    while len(o)<k:
        if p%12 in har and (not o or o[-1]-p>=2): o.append(p)
        p-=1
    return o
def sektio(cs,t0,n,ev,v,tr=0,painot=None):
    for i,(a,d,x) in enumerate(ev):
        top=max(x); m=sorted((q for q in x if q<top and top-q<12),reverse=True)   # nuotin oma sointu, jos sellainen on
        if len(m)<2: m=[]
        har=H[n][min(3,int(a+.5) if d>=.75 else int(a))][1]
        for q in alle(top,har,4):
            if len(m)>=len(cs)-1: break
            if all(abs(q-z)>1 for z in m): m.append(q)
        no=[top]+sorted(m,reverse=True)
        for j,c in enumerate(cs):
            if j<len(no): nu(c,t0+a,d,no[j]+tr,kaari(ev,i,v)-(0 if j==0 else 8),art(ev,i))
def basso(t0,n,v,kav=False):
    ev=LH[n]; low=[(a,d,min(x)) for a,d,x in ev]
    def r(p):
        while p>50: p-=12
        while p<28: p+=12
        return p
    okt=lambda x: len(x)==1 or max(x)-min(x)==12
    pts={a:(d,r(p)) for (a,d,p),(_,_,x) in zip(low,ev) if okt(x) or a%2==0}
    if kav:
        for q in(1,3):
            if q in pts or q-1 not in pts or pts[q-1][0]>1: continue
            nx=pts.get(q+1,(0,None))[1]
            if nx is None: nx=r(min(LH[min(91,n+1)][0][2]))
            c=[z for z in range(28,51) if z%12 in H[n][q][1] and z!=pts[q-1][1] and abs(z-pts[q-1][1])<=7]
            pts[q]=(1,min(c,key=lambda z:abs(z-nx)+abs(z-pts[q-1][1])*.6+(4 if z==nx else 0)))
    for a,(d,p) in sorted(pts.items()): nu(KB,t0+a,d,p,v+(5 if a%2==0 else 0),.95)
gv=[52,56,60]
def kitara(t0,n,v,iskut=(0,1,2,3)):
    global gv
    for q in iskut:
        h=H[n][q][1]; c=[]
        for g in gv: 
            z=min((z for z in range(48,68) if z%12 in h and z not in c),key=lambda z:abs(z-g)+(0 if 50<=z<=65 else 3)); c.append(z)
        gv=[(x+y)/2 for x,y in zip(sorted(c),(52,57,61))]
        for i,z in enumerate(sorted(c)): S.n(GT,t0+q+i*.012+hu(),.5 if q%2 else .62,z,v+(7 if q%2 else 0)+U(-3,3))
def pianoL(t0,n,v):
    for a,d,x in LH[n]:
        if not(len(x)==1 or max(x)-min(x)==12):
            for p in x: nu(PN,t0+a,d,p,v,.6)
def rummut(t0,i,v,tyyli='ride',fill=False,iskut=()):
    D=lambda b,n,w,u=0: S.n(10,t0+sw(b)+U(-.006,.006),.1,n,w+U(-4,4))
    for b in(0,1,1.5,2,3,3.5):
        if tyyli=='ride': D(b,51,v+(8 if b in(1,3) else -4)-(8 if b%1 else 0))
        else: D(b,46 if b in(0,2) else 42,v-(6 if b in(0,2) else 10)-(6 if b%1 else 0))
    for b in(1,3): D(b,44,v-2)
    for b in range(4): D(b,36,v-34)
    if tyyli=='ride' and v>=84:
        D(1,38,v-22);D(3,38,v-18)
    for b in random.sample([.5,1.5,2.5],1): D(b,38,U(36,56))
    for b in iskut: D(b,36,v+8); D(b,38,v-4)
    if fill:
        for b,k,w in((2,38,0),(2.5,38,-10),(3,50,6),(3.5,48,2)): D(b,k,v+2+w)
def crash(t0,v=96): S.n(10,t0,.1,49,v); S.n(10,t0,.1,36,v)
KOHTA=[]; t=0; tahti=0
def osa(nimi): KOHTA.append((nimi,t))
# ---- johdanto: koko bändi
osa('johdanto')
for n in(1,2,3,4):
    m=RH[n]; ylos=-12 if n==1 else 0
    sektio((T1,T2,TB),t,n,m,96,ylos); linja(CL,t,m,88,0 if n<3 else 0)
    sektio((AS,TS),t,n,m,80,-12 if n==1 else -12 if n>2 else 0)
    if n<3:
        for a,d,x in LH[n]:
            q=[p-(12 if n==1 else 0) for p in x]
            for c,p in zip((B2,BS_),(q[1]-(12 if q[1]>60 else 0),q[0]-12)): nu(c,t+a,d,p,88,.6 if d<2 else .85)
            nu(KB,t+a,d,q[0]-12,104,.7)
        crash(t+2,88)
    elif n==3:
        linja(BS_,t,LH[3],90,-24,max); linja(B2,t,LH[3],88,-12,min); linja(KB,t,LH[3],104,-24,min); linja(PN,t,RH[3],70)
        for q in range(4): S.n(10,t+q,.1,38,64+q*10)
    else:
        for a in(0,2):
            for c,p in((B2,55),(BS_,43),(KB,39)): nu(c,t+a,1,p,96,.5)
        crash(t,92); crash(t+2,100)
    for q in((0,1) if n<3 else ()): S.n(10,t+q,.1,44,80)
    t+=4
def komppi(n,i,bv,gv_,pv,dv,tyyli,kav=False,fill=False,iskut=()):
    basso(t,n,bv,kav); kitara(t,n,gv_); pianoL(t,n,pv); rummut(t,i,dv,tyyli,fill,iskut)
# ---- A x2
for ker in(0,1):
    osa('A trumpetti' if ker==0 else 'A klarinetti')
    for i,n in enumerate(list(range(5,20))+[20 if ker==0 else 21]):
        mata=n in(5,6,13,14); m=RH[n]
        if mata:          # matala riffi: saksofonit, torvi vastaa toisella kerralla
            sektio((AS,TS,TB),t,n,m,86,0); nu(BS_,t,1,min(LH[n][0][2]),84,.6)
            for a in(1,2,3): nu(BS_,t+a,1,max(28,min(LH[n][a][2])),76,.55)
        elif n not in(20,21):
            if ker==0: linja(T1,t,m,96); 
            else: linja(CL,t,m,96,0 if max(m[-1][2])>76 else 0); 
            if ker==1 and n not in(12,):          # puhallinten taustamatto
                for c,p in zip((AS,TS,B2),alle(66,H[n][0][1],3)): nu(c,t,1.8,p,62)
                for c,p in zip((AS,TS,B2),alle(66,H[n][2][1],3)): nu(c,t+2,1.8,p,62)
            if ker==0 and n in(9,10,17,18): sektio((AS,TS),t,n,m,72,-12)
        elif n==20: sektio((T1,T2,TB),t,n,m,92); linja(AS,t,m,78,0,min)
        else:
            sektio((T1,T2,TB),t,n,m[:1],94); 
            for c,f,tr,v in((CL,max,0,92),(AS,min,0,88),(TS,min,-12,88),(T1,max,0,88)): linja(c,t,m[1:],v,tr,f)
        if n==21:
            basso(t,n,100); crash(t,86); S.n(10,t+sw(3.5),.1,38,84)
        else: komppi(n,i,96,62,46,72 if ker==0 else 76,'hat',ker==1,i%8==7)
        t+=4
# ---- B: saksofonit, sitten vaski mukaan
osa('B saksofonit')
for i,n in enumerate(range(22,38)):
    m=RH[n]
    sektio((AS,TS),t,n,m,92,0 if n<29 else -12); 
    if n not in(28,36): linja(BS_,t,[e for e in m if e[1]>=.75],74,-24)
    if n>=29: linja(CL,t,m,92)
    if n>=30:
        ac=[e for e in m if e[1]>=.75 or n in(33,36,37)]; sektio((T1,T2,TB,B2),t,n,ac,88,-12 if max(m[0][2])>80 or n in(30,31,33,36) else 0)
    if n==28:             # marcato-katko: matalat torvet
        sektio((T1,T2),t,n,m,90)
        for c,tr in((KB,0),(BS_,0),(B2,12),(TB,12),(PN,0)): linja(c,t,LH[28],100 if c!=PN else 74,tr,min)
        crash(t,78)
    elif n==29: basso(t,n,100); crash(t,74); [S.n(10,t+sw(b),.1,k,w) for b,k,w in((2,38,70),(3,38,80),(3.5,50,88))]
    elif n==36: basso(t,n,100); linja(BS_,t,LH[n],88,0,max); kitara(t,n,62); rummut(t,i,76,'hat')
    elif n==37: komppi(n,i,98,62,50,80,'hat'); crash(t+2,84)
    else: komppi(n,i,96,64,46,78,'hat' if n<30 else 'ride')
    t+=4
# ---- välisoitto: unisono
osa('välisoitto')
for n in(38,39,40,41):
    o=-12 if n>39 else 0
    for c,f,tr,v in((CL,max,0,92),(T1,min if n<40 else min,0,94),(AS,min,0,84),(TS,min,-12,86),(TB,min,-12,86),(BS_,min,-24,86),(PN,max,0,66),(PN,min,0,66),(KB,min,-36,104)):
        ev=[(a,d,x) for a,d,x in RH[n]]; 
        for i,(a,d,x) in enumerate(ev):
            p=f(x)+tr+o
            while c==KB and p<28: p+=12
            while c==T1 and p<58: p+=12
            while c==BS_ and p<36: p+=12
            if n==41 and a==3 and c==KB: continue
            nu(c,t+a,d,p,kaari(ev,i,v)+(n-38)*2,art(ev,i))
    if n==39: crash(t+2,84)
    if n==41: crash(t+3,100)
    if n<40:
        for q in range(4 if n==38 else 2): S.n(10,t+q,.1,38,58+(n-38)*16+q*5)
    t+=4
# ---- trio: piano, sitten sordinoitu trumpetti ja klarinetti
osa('trio piano')
for i,n in enumerate(range(42,58)):
    m=RH[n]; pno=i<8
    if i==8: osa('trio sordiino')
    if pno:
        for j,(a,d,x) in enumerate(m):
            for p in x: nu(PN,t+a,d,p,kaari(m,j,84)-(0 if p==max(x) else 12),art(m,j)+.1)
    else:
        linja(HM,t,m,92); linja(CL,t,m,72,0,lambda x:sorted(x)[-2] if len(x)>2 else max(x))
        if n!=57:
            for q in(0,2):
                for c,p in zip((AS,TS,B2),alle(64,H[n][q][1],3)): nu(c,t+q,2,p,56,.95)
    if n==57:
        basso(t,n,104); linja(BS_,t,LH[n][1:],90,0,max); linja(TB,t,LH[n][1:],88,12,min); [S.n(10,t+sw(b),.1,k,w) for b,k,w in((0,36,80),(1,38,60),(2,38,74),(2.5,38,66),(3,50,90),(3.5,48,92))]
    else: komppi(n,i,92,58,0 if pno else 44,64 if pno else 70,'hat',not pno,n==49)
    t+=4
# ---- stomp 1: vaski lyö, saksofonit vastaavat
VAS={58:"3:r 1:D4 1:r 1:G4 1:B4 1:Gn4",60:"3:r 1:D4 1:r 1:B4 1:Gn4 1:En4",62:"3:r 1:G4 1:r 1:B4 1:Gn4 1:B4",66:"3:r 1:D4 1:r 1:G4 1:B4 1:Gn4",68:"3:r 1:D4 1:r 1:B4 1:Gn4 1:En4",70:"3:r 1:G4 1:r 1:B4 1:Gn4 1:B4"}
osa('stomp 1')
for i,n in enumerate(range(58,74)):
    m=RH[n]
    if n in(64,65,72): sektio((AS,TS),t,n,m,92); linja(CL,t,m,88); sektio((T1,T2,TB),t,n,[e for e in m if e[1]>=.75],80,0)
    elif n==73:
        sektio((T1,T2,TB,B2),t,n,m[:1],96); linja(T1,t,m[1:],94,0,min); linja(T2,t,m[1:],84,0,min); linja(CL,t,m[1:],88,0,min)
    else:
        sektio((T1,T2,TB,B2),t,n,m,96)
        if n in VAS: 
            e=bar(VAS[n],K5); linja(AS,t,e,84); linja(TS,t,e,88,-12); linja(BS_,t,e,78,-24)
        elif i>=8 and n!=71: linja(CL,t,bar("1:r 1:F5 1:A5 1:r 1:D6 1:Cf6 1:A5 1:F5",K5),84)
    if n==73: basso(t,n,106); crash(t,96); [S.n(10,t+sw(b),.1,k,84) for b,k in((1,38),(1.5,38),(2.5,38),(3,48))]
    else: komppi(n,i,102,66,46,88,'ride',True,i%8==7,[a for a,d,_ in m if n not in VAS][:2])
    if i in(0,8): crash(t,92)
    t+=4
# ---- soolot stompin soinnuille (omat)
TSO=["1:r 1:B3 1:D4 1:G4 2:B4 1:Gn4 1:B4","3:A4 1:F4 1:D4 1:Cf4 1:An3 1:Cf4","3:B3 1:D4 2:En4 1:Gn4 1:B4","1:D5 1:B4 1:A4 1:F4 2:A4 2:r",
     "1:r 1:G4 1:B4 1:D5 1:En5 1:D5 1:B4 1:Gn4","2:A4 1:F4 1:D4 2:F4 2:B4","1:Gn4 1:B4 1:D5 1:C5 1:B4 1:Gn4 1:E4 1:C4","2:E4 1:Gn4 1:B4 1:A4 1:Gf4 1:E4 1:Cf4"]
CSO=["1:B4 1:D5 1:G5 3:B5 1:En5 1:Gn5","3:A5 1:F5 1:An5 1:F5 1:Cf5 1:D5","1:G5 1:D5 1:B4 1:D5 1:En5 1:Gn5 1:B5 1:D6","2:D6 1:Cf6 1:A5 1:F5 1:D5 1:Cf5 1:A4",
     "1:B4 1:D5 1:G5 1:D5 1:Gn5 1:En5 1:B5 1:Gn5","2:A5 1:F5 1:A5 2:B5 1:A5 1:F5","1:Gn5 1:B5 1:D6 1:B5 1:C6 1:A5 1:Gf5 1:E5","2:D5 6:r"]
osa('tenorisoolo')
for i,n in enumerate(range(58,74)):
    if i==8: osa('klarinettisoolo')
    ev=bar((TSO+CSO)[i],K5); linja(TS if i<8 else CL,t,ev,100 if i<8 else 98,-0 if i<8 else 0)
    if n!=73:
        if i<8:
            for q in(0,2):
                for c,p in zip((TB,B2),alle(63,H[n][q][1],2)): nu(c,t+q,2,p,54,.95)
        elif n in VAS or n in(67,69): sektio((T1,T2,TB,B2),t,n,RH[n],70,-0); 
        basso(t,n,100,True); kitara(t,n,66); pianoL(t,n,44); rummut(t,i,82,'ride',i%8==7)
    else:                 # nousu loppukertaukseen
        linja(T1,t,RH[73][1:],98,0,min); linja(T2,t,RH[73][1:],90,0,min); linja(TB,t,RH[73][1:],92,-12,min); basso(t,n,106); [S.n(10,t+sw(b),.1,k,w) for b,k,w in((0,38,70),(1,38,86),(1.5,38,92),(2,38,60),(2.5,38,92),(3,50,98),(3.5,48,94))]
    if i==8: crash(t,84)
    t+=4
# ---- stomp 2: trumpettiriffi, saksofonit vastaavat
osa('stomp 2')
SV={74:"2:r 1:B4 1:D5 1:En5 1:D5 2:B4",76:"2:r 1:B4 1:D5 2:En5 1:D5 1:B4",78:"2:r 1:G4 1:B4 1:D5 1:B4 2:Gn4",83:"2:r 1:F4 1:A4 2:Cf5 2:r",85:"2:r 1:A4 1:F4 2:Cf5 2:r"}
for i,n in enumerate(range(74,92)):
    m=RH[n]
    if n in(79,80,81):
        sektio((AS,TS),t,n,m,94); linja(CL,t,m,92); 
        if n==79: sektio((T1,T2,TB,B2),t,n,m,92)
        else: sektio((T1,T2,TB),t,n,[e for e in m if e[1]>=.75],88)
        linja(BS_,t,LH[n],84,-0,min)
    elif n<90:
        linja(CL,t,m,92); sektio((T1,T2,TB,B2),t,n,[(a,d,[min(x)]) for a,d,x in m],100)
        if n in SV: e=bar(SV[n],K5); sektio((AS,TS,BS_),t,n,e,94)
        elif n>=87: sektio((AS,TS),t,n,[(a,d,[min(x)]) for a,d,x in m],88,-12); linja(BS_,t,LH[n],90,0,max)
    if n<87: komppi(n,i,104,68,46,92,'ride',True,n==81,[a for a,d,_ in m][:2] if n<79 or n>81 else ())
    elif n<90: komppi(n,i,106,68,46,94,'ride',False,n==89,(0,1,2,3))
    if i in(0,8): crash(t,102)
    if n==90:
        linja(CL,t,m,94); m2=[(a,d,[min(x)-(12 if min(x)>80 else 0)]) for a,d,x in m]; sektio((T1,T2,TB,B2),t,n,m2,100); sektio((AS,TS),t,n,m2,88,-12); basso(t,n,108); linja(BS_,t,LH[n],92,0,max)
        [S.n(10,t+sw(b),.1,k,w) for b,k,w in((0,38,88),(0,36,96),(1,38,84),(1,36,96),(2,38,88),(2,36,96),(3,50,96),(3.5,48,98))]
    if n==91:             # Db9 fermaatti
        KESTO=5.5
        for c,p,v in((T1,75,104),(T2,71,96),(TB,65,96),(B2,59,90),(CL,87,92),(AS,68,90),(TS,59,88),(BS_,37,94),(KB,37,108),(PN,49,72),(PN,65,70),(PN,71,70),(PN,75,72),(GT,53,70),(GT,59,70),(GT,63,70)): S.n(c,t+U(0,.02),KESTO,p,v)
        crash(t,108); 
        for j in range(20): S.n(10,t+.3+j*.26,.1,51,44-j*.6)
        S.n(KB,t+KESTO+.05,.5,25+12,104); crash(t+KESTO+.05,92); S.n(10,t+KESTO+.05,.1,38,96); 
        S.e.append((round((t+2)*480),-1,b'\xff\x51\x03'+int(6e7/150).to_bytes(3,'big')))
    t+=4
def yksi(c):                # yksiääninen: edellinen nuotti loppuu ennen seuraavaa, samaan aikaan alkavista jää kovempi
    ev=sorted(x for x in S.e if x[2][0] in(0x90|c-1,0x80|c-1)); S.e=[x for x in S.e if x[2][0] not in(0x90|c-1,0x80|c-1)]
    no=[]
    for i,(a,o,m) in enumerate(ev):
        if m[0]>>4==9: no.append([a,next(b for b,_,z in ev if b>a and z[0]>>4==8 and z[1]==m[1]),m[1],m[2]])
    u=[]
    for n in no:
        if u and n[0]-u[-1][0]<60:
            print('tupla',c,round(n[0]/1920,2),u[-1][2],n[2])
            if n[3]<=u[-1][3]: continue
            u.pop()
        u.append(n)
    for i,(a,b,p,v) in enumerate(u):
        if i+1<len(u): b=min(b,u[i+1][0]-(14 if u[i+1][2]==p else 4))
        S.e+=[(a,2,bytes([0x90|c-1,p,v])),(max(b,a+20),1,bytes([0x80|c-1,p,0]))]
for c in(T1,T2,TB,B2,CL,AS,TS,BS_,HM,KB): yksi(c)
S.save('king-porter-stomp.mid')
if __name__=='__main__':
    for n,b in KOHTA: print(n,'%d:%04.1f'%divmod(b*60/BPM,60),end=' | ')
    print('tahteja',t/4)
    on={}
    for a,_,m in S.e:
        if m[0]>>4==9 and m[0]&15!=9: on.setdefault((m[0]&15)+1,[]).append(m[1])
    print({c:(min(x),max(x),len(x)) for c,x in sorted(on.items())})
    sä={}; päällä=0                    # yksiääniset soittimet eivät saa soittaa kahta nuottia
    for a,o,m in sorted(S.e):
        c=(m[0]&15)+1
        if c in(1,2,3,4,5,6,7,11,12,13) and m[0]>>4 in(8,9):
            z=sä.setdefault(c,set())
            if m[0]>>4==8: z.discard(m[1])
            else:
                if z: päällä+=1; print('päällekkäin',c,KOHTA[-1] and [n for n,b in KOHTA if b*480<=a+20][-1],round(a/480/4,2),z,m[1]) if päällä<25 else 0
                z.add(m[1])
    print('päällekkäisiä',päällä)
    if len(sys.argv)>1:
        import numpy as np,wave
        rj=[b*60/BPM for _,b in KOHTA]+[t*60/BPM]; print('        '+' '.join('%-6s'%n.replace('trio ','t.')[:6] for n,_ in KOHTA))
        for c,nimi in zip((1,2,3,12,4,5,6,7,8,9,11,13,10),'tp1 tp2 tb1 tb2 cl alto ten bari pno git bas hrm rum'.split()):
            q=midi.Song(BPM); q.e=[x for x in S.e if x[2][0]==255 or x[2][0]&15==c-1]; q.save('/tmp/s%d.mid'%c)
            subprocess.run(['python3',os.environ['MIDISIDIOUS']+'/tools/render.py','/tmp/s%d.mid'%c,'-o','/tmp/s%d.wav'%c,'--bank','popjazz','--reverb','0'],check=True,capture_output=True)
            w=wave.open('/tmp/s%d.wav'%c); x=np.frombuffer(w.readframes(-1),'<i2').reshape(-1,w.getnchannels())/32768; f=w.getframerate()
            r=[]
            for a,b in zip(rj,rj[1:]):
                y=x[int(a*f):int(b*f)]; k=np.sqrt((y**2).mean()+1e-12); r.append('%6.1f'%(20*np.log10(k)) if k>2e-4 else '   -  ')
            print('%-6s'%nimi,' '.join(r))
