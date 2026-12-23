# Vihreähiha (Greensleeves, perinteinen, painettu 1580-luvulla). Suomennos ja keskiaikatyylinen sovitus omia.
from apu import Yhtye,kuoro
E8=.44; Y=Yhtye({'luuttu':(25,96,44),'kampiliira':(22,50,64),'psalttari':(46,124,30),'harppu':(47,116,96),'gittern':(107,84,92),'teorbi':(33,92,64),'rebec':(41,116,82),
 'nokka':(75,58,46),'huilu':(74,90,76),'skalmeija':(69,48,36),'gambat':(49,96,64),'keha':(118,112,58),'tiuut':(113,42,92),'kello':(15,60,64)},4)
N=lambda w,t,d,p,v:Y.n(w,1+t*E8,d*E8,p,v)
CH={'Am':(45,(52,57,60,64)),'G':(43,(50,55,59,62)),'E':(40,(52,56,59,64)),'C':(48,(52,55,60,64))}
VC='Am Am G G Am Am E E Am Am G G Am E Am Am'.split(); KC='C C G G Am Am E E C C G G Am E Am Am'.split()
A,B,C,D,EE,F,G,Gs,g,e,f=69,71,72,74,76,78,79,68,67,64,66
# säe = [(tavu, [(sävel, kesto), ...])]; säkeistö alkaa kohotahdilla, viimeinen sävel jättää tilan seuraavalle
V1=[[(A,1)],[(C,2)],[(D,1)],[(EE,1.5),(F,.5)],[(EE,1)],[(D,2)],[(B,1)],[(g,1.5),(A,.5)]]
V2=[[(B,1)],[(C,2)],[(A,1)],[(A,1.5),(Gs,.5)],[(A,1)],[(B,2)],[(Gs,1)],[(e,2)]]
V4=[[(B,1)],[(C,1.5),(B,.5)],[(A,1)],[(Gs,1.5),(f,.5)],[(Gs,1)],[(A,2)],[(A,1)],[(A,2.6)]]
K1=[[(G,3)],[(G,1.5)],[(F,.5),(EE,1)],[(D,2)],[(B,1)],[(g,1.5)],[(A,.5)],[(B,1)]]
K2=[[(C,2)],[(A,.5)],[(A,.5)],[(A,1.5),(Gs,.5)],[(A,1)],[(B,2)],[(Gs,1)],[(e,3)]]
K4=[[(C,1.5)],[(B,.5)],[(A,1)],[(Gs,1.5),(f,.5)],[(Gs,1)],[(A,2)],[(A,1)],[(A,2.6)]]
SAK=[' oi| kul| ta| vää| rin| koh| te| lit',' kun| kyl| mäs| ti| mun| työn| sit| pois',' vaik| kau| an| sua| mä| ra| kas| tin',' ja| rie| mui| ta| sain| luo| na| si',
 ' sun| kä| te| si| hin| kai| ken| toin',' min| mie| le| si| vain| ha| lu| si',' mä| hen| gen| se| kä| maa| ni| soin',' sun| rak| kau| tes| jos| sai| sin| vain',
 ' nyt| hy| väs| ti| oi| ar| maa| ni',' sua| ju| ma| la| ain| var| jel| koon',' mä| sul| le| us| kol| li| nen| oon',' oi| tu| le| ra| kas| ta| mua| taas']
ALKU=[{0,1,3,5},{0,1,4,5,7},{0,1,3,4,5},{0,1,4,5},{0,1,5,7},{0,1,4,5},{0,1,3,5,7},{0,1,4,5,7},{0,1,4,5},{0,1,4,5},{0,1,3,7},{0,1,3,6,7}]
def tavut(i): return [(' ' if k in ALKU[i] else '')+x.strip() for k,x in enumerate(SAK[i].split('|'))]
KER=[[' vih','re','ä','hi','ha',' rie','mu','ni'],[' vih','re','ä','hi','ha',' on','ne','ni'],[' vih','re','ä','hi','ha',' kul','ta','ni'],[' muu','ta',' en',' kos','kaan',' ra','kas','ta']]
def saie(sl,ty):                                      # tavut sävelille; melismassa vokaali jatkuu
    assert len(sl)==len(ty),ty; o=[]
    for ns,s in zip(sl,ty):
        if len(ns)==1: o.append((s,*ns[0])); continue
        k=max(i for i,c in enumerate(s) if c in 'aeiouyäö'); a,b=s[:k+1],s[k+1:]
        o+=[(a,*ns[0]),(s[k]+b,*ns[1])]
    return o
SOLO={}
def laula(w,t,q,tr=0,db=0): SOLO.setdefault(w,[]).append((1+t*E8,db,[(s,p+tr,d*E8) for s,p,d in q]))
def soita(w,t,q,v,tr=0):
    for _,p,d in q: N(w,t,d*.95,p+tr,v+(6 if d>=2 else 0)); t+=d
saek=[lambda t,i,j=k:(t+12*j-1,saie((V1,V2,V1,V4)[j],tavut(4*i+j))) for k in range(4)]
kert=[lambda t,j=k:(t+12*j,saie((K1,K2,K1,K4)[j],KER[j])) for k in range(4)]
def aani(q,t,t0,cs,mode):                             # kertosäkeen muut äänet soinnusta
    o=[]; x=t
    for s,p,d in q:
        b,a=CH[cs[min(15,int((x-t0+.01)//3))]]; al=[n for k in (0,12) for n in (y+k for y in a)]
        if mode=='altto': n=max([n for n in al if n<=p-3 and n>=55] or [p-5])
        elif mode=='tenori': n=min((n for n in a),key=lambda n:abs(n-(60 if len(o)==0 else o[-1][1])))
        else: n=b
        o.append((s,n,d)); x+=d
    return o
def tausta(t,cs,bv=0,drum=0,lute=0,drone=0,psal=0,gam=0,harp=0,gitt=0):
    for i,c in enumerate(cs):
        T=t+3*i; b,a=CH[c]
        if bv: N('teorbi',T,2.8,b if b<48 else 36,bv-(12 if i%2 else 0))
        if lute:
            for k,n in enumerate((0,2,3) if i%2==0 else (1,3,2)): N('luuttu',T+k,min(2.2,2.95-k),a[n],lute+(12 if k==0 else 0))
        if psal: [N('psalttari',T+o,min(1.5,2.95-o),n+12,psal-(10 if o else 0)) for o in (0,2) for n in (a[0],a[1])]
        if harp: [N('harppu',T+k,min(2.5,2.95-k),n+12,harp) for k,n in enumerate((a[0],a[1],a[3]))]
        if gitt: [N('gittern',T+o,1.8 if o==0 else .95,n,gitt-(14 if o else 0)) for o in (0,2) for n in (a[1:] if o==0 else a[2:])]
        if gam and (i==0 or cs[i-1]!=c or i%2==0): [N('gambat',T,5.8 if i+1<16 and cs[i+1]==c and i%2==0 else 2.9,n,gam) for n in (b if b>=43 else b+12,b+7 if b<48 else 55,a[1])]
        if drum:                                       # rauhallinen poljento: isku ja kohotahti
            for o,n,d in (((0,38,0),(2,57,-34)) if i%2==0 else ((0,45,-22),)): N('keha',T+o,.5,n,drum+d)
            if i%2==0: N('tiuut',T,1,93,drum-40)
    if drone:                                          # kampiliiran bordunakvintti
        i=0                                            # E-soinnun ajaksi a-kielet vaikenevat
        while i<len(cs):
            j=i
            while j<len(cs) and (cs[j]=='E')==(cs[i]=='E'): j+=1
            for n in ((52,) if cs[i]=='E' else (45,52,57)): N('kampiliira',t+3*i,3*(j-i)-.1,n,drone)
            i=j
# ---- alku: borduna, luuttu ja nokkahuilun kutsu
for n in (45,52,57): N('kampiliira',0,11.9,n,66)
for i,c in enumerate(('Am','Am','E','Am')):
    if i: [N('luuttu',3*i+k,2.4,CH[c][1][n],76) for k,n in enumerate((0,2,3))]
soita('nokka',3,[(0,C,1.5),(0,B,.5),(0,A,1),(0,Gs,1.5),(0,f,.5),(0,Gs,1),(0,A,3)],80); t=12
def kertosae(t,taso,koko=False):
    for j in range(4):
        x,q=kert[j](t); laula('nainen1',x,q,0,taso); laula('nainen2',x,q,0,taso-3); laula('lapsi',x,q,0,taso-4)
        for w,m in (('altto','altto'),('tenori','tenori'),('basso','basso')):
            z=aani(q,x,t,KC,m); laula(w,x,z,0,taso-2)
            if koko: laula(w+'2',x,z,0,taso-4)
        soita('rebec',x,q,84); soita('nokka',x,q,64,12)
        if koko: soita('skalmeija',x,q,92); soita('huilu',x,q,88)
# 1. nainen ja luuttu
for j in range(4): laula('nainen1',*saek[j](t,0),0,2)
tausta(t,VC,lute=80,drone=50,gam=0); t+=48
kertosae(t,-1); tausta(t,KC,bv=88,drum=66,lute=80,psal=62,gam=56); t+=48
# 2. mies, rebec vastaa säkeiden välissä ja gittern rytmittää
for j in range(4):
    x,q=saek[j](t,1); laula('mies1',x,q,-12,2)
    soita('rebec',t+12*j+9,[(0,e if j%2 else 62,1),(0,f if j%2 else e,1),(0,Gs if j%2 else g,1)] if j<3 else [(0,A,3)],70)
tausta(t,VC,bv=86,drum=58,gitt=72,drone=58,gam=50); t+=48
kertosae(t,-1); tausta(t,KC,bv=94,drum=72,gitt=74,psal=70,gam=62); t+=48
# välisoitto: puolikas säkeistö estampiena, rebec soittaa toista ääntä soinnun sävelillä
for j in (2,3):
    x,q=saek[j](t-24,2); soita('huilu',x,q,98); soita('nokka',x,q,80,12); soita('rebec',x,aani(q,x,t-24,VC,'altto'),82)
tausta(t,VC[8:],bv=88,drum=82,gitt=70,psal=74); t+=24
# 3. hiljainen hyvästi: nainen ja mies oktaaveissa, harppu
for j in range(4):
    x,q=saek[j](t,2); laula('nainen1',x,q,0,1); laula('mies1',x,q,-12,-1)
tausta(t,VC,harp=74,gam=52,bv=60); N('kello',t,14,45,70); N('kello',t+24,14,45,66); t+=48
kertosae(t,1,True); tausta(t,KC,bv=94,drum=84,lute=80,gitt=66,psal=76,gam=70); N('kello',t,12,45,86); t+=48
for k,n in enumerate((33,45,52,57,64,69,76,81)): N('luuttu' if n>40 else 'teorbi',t+k*.2,8,n,92); N('harppu',t+.3+k*.28,8,min(n+12,93),84)
for n in (45,52,57,64): N('kampiliira',t,8,n,70); N('gambat',t,7,n,62)
for w,p in (('nokka',81),('rebec',69),('huilu',76)): N(w,t,6.5,p,82)
N('keha',t,1,38,84); N('tiuut',t,1,93,80); N('kello',t,14,45,92)
for w,p in (('nainen1',69),('nainen2',69),('lapsi',76),('altto',64),('tenori',57),('basso',45)): laula(w,t,[(' aa',p,6)],0,-3)
VO={'nainen1':('nainen',1,.7,1.3,0,-.12,0,0),'nainen2':('nainen',1.05,.9,1.3,0,-.5,7,14),'lapsi':('lapsi',.97,.8,1.3,0,.1,-6,9),'altto':('nainen',.94,.8,1.3,0,.45,4,10),
 'tenori':('mies',1.06,1,1.3,0,.3,-4,6),'basso':('mies',.92,1,1.3,0,-.3,3,8),'mies1':('mies',1,.9,1.3,0,.1,0,0),'altto2':('nainen',.97,1,1.3,0,.65,-7,19),'tenori2':('mies',1.1,1.3,1.3,0,.55,8,16),'basso2':('mies',.88,1.3,1.3,0,-.55,-6,13)}
kuoro('kuoro.txt',[(v,SOLO[n]) for n,v in VO.items()]); Y.kirjoita('vihreahiha.mid',1+t*E8+7); print('kesto %.0f s'%(t*E8+8))
for i in range(12): print(''.join(tavut(i)).strip())
