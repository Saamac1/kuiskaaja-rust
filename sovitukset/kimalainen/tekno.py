# Teknoversion asetukset (korvaa osat.py:n, sama muoto). Neljäsosa on basarin isku; kuudestoistaosa on RUUDUT ruutua, 5 = 150 iskua minuutissa.
# Muoto: 16 iskun intro, tahdit 1-50, nostatus 1, tahdit 51-90, tahdit 39-50 uudestaan, pitkä nostatus 2, tahdit 51-101.
# Nostatus: kimalainen jää värisemään e:n ympärille (tahti 45), sen alle trance-soinnut; tahdit 51-58 ovat nostatuksen loppukiri.
RUUDUT=float(sys.argv[3]) if len(sys.argv)>3 else 5
ALKU_=16; N1,N2=32,64; TOI=ALKU_+180+N1
def A(b,i=0): return ALKU_+2*(b-1)+i+(N1 if b>=51 else 0)
def B(b,i=0): return TOI+2*(b-39)+i+(N2 if b>=51 else 0)
X1,X2=A(50,2),B(50,2)                                        # nostatusten alut
TEMPO=[(0,750/RUUDUT)]
TA_=lambda n:int(n[0]//2)+1; VAR=[n for n in NN if TA_(n)==45 and n[4]==0]
NN=[[P(TA_(n))+n[0]%2]+n[1:] for P,a,b in ((A,1,90),(B,39,102)) for n in NN if a<=TA_(n)<=b]
for x,l in ((X1,N1),(X2,N2)):                                # värinä nousee oktaavin puolivälissä
    NN+=[[x+2*i+n[0]%2,n[1],n[2]-(12 if 2*i<l/2 else 0)]+n[3:] for i in range(l//2) for n in VAR]
NN.sort(key=lambda n:n[0]); LOPPU=B(102)
for k,g,m,d,pa in (('arp',91,-31,-25,74),('sid',34,-28,-23.5,64),('drone',88,-28,-27.5,64),('happo',37,-28,-27,52),('super',96,-28,-28,64),('naps',108,-32,-30,92),('kohina',123,-28,-31,64),('pulssi',1,-28.4,-35,44),('vaski',57,-28,-29,80),('kvintti',63,-28,-31,46),
 ('surina',85,-28,-29,64),('kantti',81,-27.4,-31,64),('saha',82,-28,-29,64),('ohut',69,-28,-31,64)): NUM[k]=g; MIT[g]=m; TASO[k]=(d,pa)
LY=dict(sarja=(112,64)); NAPP=()
CFG='''[program 37]
volume = 1.9
wave = saw
decay = 0.22
sustain = 0.3
release = 0.05
cutoff = 2600
resonance = 8
filter_env = 1.6
filter_decay = 0.09
filter_expr = 4
glide = 0.03
reverb = 0.5
[program 34]
volume = 1.05
wave = square
attack = 0.003
decay = 0.2
sustain = 0.8
release = 0.03
pwm = 0
filter = low
cutoff = 650
resonance = 0.8
filter_env = 0.8
filter_decay = 0.1
sub = 0
drive = 0
reverb = 0
[program 88]
volume = 1.7
wave = saw
attack = 0.03
decay = 0.2
sustain = 0.95
release = 0.09
unison = 3
unison_detune = 26
unison_width = 0.5
sub = 0
reverb = 0.6
filter = low
cutoff = 5200
resonance = 2.2
filter_env = 0
filter_expr = 3
glide = 0.11
tremolo = 0.35
tremolo_rate = 16.7
vibrato = 14
vibrato_rate = 5
[program 96]
volume = 1.1
wave = saw
attack = 0.01
decay = 0.3
sustain = 0.85
release = 0.12
reverb = 0.9
unison = 3
unison_detune = 22
unison_width = 0.9
filter = low
cutoff = 9000
resonance = 0.9
filter_env = 0
filter_expr = 4
[program 123]
volume = 4
wave = noise
attack = 0.3
decay = 0.1
sustain = 1
release = 0.02
filter = band
cutoff = 7000
resonance = 1.5
filter_expr = 4
reverb = 0.9
'''+''.join('[program %d]\nreverb = %g\n'%x for x in ((91,.5),(108,1),(57,.9),(63,.6),(81,.6),(85,.6),(1,.7)))

KO,BA='arp','arp:s'
def jakso(P):                                                # samat soittimet kummallakin kierroksella
    return [(P(39),'kantti:.55',KO,BA),(P(45),'kantti:.55',KO,'vaski'),(P(50),'kantti:.55',KO,BA),(P(51),'happo:.5 surina:.5','vaski kvintti:.8',BA),
     (P(59),'surina:.45 kantti:.4',KO,BA),(P(67),'surina:.5',KO,BA),(P(75),'surina:.6 kantti:.5',KO+' vaski:y',BA+' kvintti:l'),(P(79),'surina:.5','vaski kvintti:.8',BA),(P(87),'surina:.45 kantti:.4',KO,BA)]
SOIT=[(0,'kantti',KO,BA),(A(1),'surina kantti',KO,BA),(A(5),'kantti',KO,BA),(A(7),'kantti:.55',KO,BA),(A(15),'kantti:.55',KO,BA),(A(23),'kantti:.5','pulssi','pulssi')]+sorted(jakso(A)+[(X1,'happo:.35 kantti:.2',KO,BA)])+sorted(jakso(B)+[(X2,'happo:.35 kantti:.2',KO,BA)])+[(B(91),'kantti:.6','pulssi','pulssi'),(B(95),'surina:.45 kantti:.4',KO,BA)]
def vo(P): return [(P(39),.75),(P(45),.85),(P(50,2),.6,'r'),(P(51),.85,'r'),(P(58,1.9),1.05),(P(59),1.),(P(75),1.1),(P(87),1.,'r')]
DY=[(0,.7),(A(1),1.),(A(5),.7,'r'),(A(7),.75),(A(15),.85),(A(23),.7)]+vo(A)+vo(B)+[(B(91),.75,'r'),(B(99),1.1),(LOPPU+9,1.1)]
# ==== LYOMAT
KI,TA,VI,HA,AV,PE=36,39,38,42,46,49                          # basari, taputus, virveli, haitsu, avohaitsu, pelti
POT=[]                                                       # basarin iskut: pumppaus seuraa näitä
def isku(t,p,v): lyo('sarja',T(t),p,v,.08)
TAUKO=set()                                                  # iskut, joilta basari jää pois ennen jakson vaihtoa
def potku(a,b,v=118,vali=1):
    t=a
    while t<b-.01:
        if t not in TAUKO: isku(t,KI,v); POT.append(t)
        t+=vali
def haitsut(a,b,avo=70,kuu=0):
    for t in range(int(a),int(b)):
        if avo: isku(t+.5,AV,avo)
        if kuu:
            for k in (0,.25,.75): isku(t+k,HA,kuu*(1 if k else .75))
def taputus(a,b,v=92):
    for t in range(int(a),int(b)):
        if (t-int(a))%2: isku(t,TA,v)
def nousu(a,b,v0=30,v1=110):                                 # virvelin nousu: kahdeksasosista kuudestoistaosiin
    t=a
    while t<b-.01: isku(t,VI,v0+(v1-v0)*(t-a)/(b-a)); t+=.5 if t<a+(b-a)/2 else .25
def kiri(a,b,v0=34,v1=120):                                  # nostatuksen virveli: 1/4, 1/8, 1/16, 1/32
    t=a
    while t<b-.01: x=(t-a)/(b-a); isku(t,VI,v0+(v1-v0)*x); t+=(1,.5,.25,.125)[min(3,int(x*4))]
# ---- harmonia iskuittain: basson sävel ja soinnun sävelluokat säestyksestä; paikallaan leijuvissa kohdissa määrätty
PAK={}
for r,bas,sv in ((range(23,29),9,(9,4)),(range(29,31),5,(5,9,1)),(range(31,37),2,(2,9)),(range(37,39),10,(10,2,6)),(range(44,45),4,(4,8,11)),(range(45,50),4,(9,0,4)),(range(50,51),4,(4,8,11)),(range(51,55),9,(9,0,4)),(range(55,59),4,(4,8,11)),(range(91,99),9,(9,0,4)),(range(99,103),9,(9,0,4))):
    for b in r: PAK[b]=(bas,sv)
POIK={(20,0):(2,(2,5,9)),(41,1):(2,(2,6,9)),(42,1):(2,(2,5,9)),(72,0):(2,(2,5,9)),(74,1):(4,(4,8,11))}   # vajaat soinnut käsin
def sointu(q):                                               # basso soittaa soinnun perussäveltä, ei käännöksen alinta säveltä
    q=set(q); best=None
    for r_ in range(12):
        for m in ((0,4,7),(0,3,7),(0,4,7,10),(0,3,6)):
            c=[(r_+x)%12 for x in m]; v=2*len(q&set(c))-2*len(q-set(c))-len(set(c)-q)+(.5 if r_ in q else 0)
            if best is None or v>best[0]: best=(v,r_,tuple(c[:3]))
    return best[1:]
HAR={}; ed=(9,(9,0,4))
SAE_=[n for n in NN if n[4]]
TAH={P(b,i):b for P,a,c in ((A,1,90),(B,39,102)) for b in range(a,c+1) for i in (0,1)}
KULKU=[(9,(9,0,4)),(5,(5,9,0)),(0,(0,4,7)),(4,(4,7,11)),(9,(9,0,4)),(5,(5,9,0)),(2,(2,5,9)),(4,(4,8,11))]   # Am F C Em Am F Dm E
for t in range(int(LOPPU)):
    if t<ALKU_: HAR[t]=ed; continue
    if t not in TAH: x,l=(X1,N1) if t<X1+N1 else (X2,N2); HAR[t]=ed=KULKU[(t-x)*8//l]; continue
    b=TAH[t]; q=[n for n in SAE_ if t-.01<=n[0]<t+.3]
    if b in PAK: ed=PAK[b]
    elif (b,(t-ALKU_)%2) in POIK: ed=POIK[b,(t-ALKU_)%2]
    elif q and not {n[2]%12 for n in q}<=set(ed[1]): ed=sointu(n[2]%12 for n in q)
    HAR[t]=ed
# ---- basso: urkupiste. Yksi sävel jaksoa kohti, soinnut vaihtuvat sen yllä; dominantti (E) vain kokonaisen tahdin kohdissa
URK={b:9 for b in range(1,103)}; URK.update({b:2 for b in list(range(15,23))+list(range(67,74))}); URK.update({b:7 for b in range(39,43)}); URK.update({b:4 for b in list(range(43,51))+[74,82,86]})
def basso(a,b,kuvio,v=100):
    for t in range(int(a),int(b)):
        p=URK[TAH[t]] if t in TAH else HAR[t][0]; p+=36 if p<8 else 24                    # A1, D2, E2, G2
        for x in (0,.5): S.append(('sid@',T(t+x),(T(t+.5)-T(t))*.86,p+(kuvio if x and (t-int(a))%4==3 else 0),v*(1 if x else .85)))
OFF,RUL=0,12                                                 # kahdeksasosia samalla sävelellä; pudotuksissa neljän iskun viimeinen hyppää oktaavin
def happo(a,b,f0,f1,v=96):                                   # happolinja: 16 askelta, korostukset oktaavissa, suodatin aukeaa f0 -> f1
    KUV=[0,0,12,0,None,0,3,12,0,None,12,0,0,10,None,7]
    for t in range(int(a),int(b)):
        p=HAR[t][0]; p+=48 if p<8 else 36
        for k in range(4):
            i=((t-int(a))%4)*4+k; o=KUV[i]
            if o is None: continue
            if o in(3,7,10): o=min((x-HAR[t][0])%12 for x in HAR[t][1] if x!=HAR[t][0]) if len(HAR[t][1])>1 else 0
            S.append(('happo@',T(t+k*.25),(T(t+.25)-T(t))*(1.05 if i in(2,6,10) else .7),p+o,v*(1.2 if o==12 else .9)))
    suod('happo@',a,b,f0,f1)
def suod(w,a,b,f0,f1):
    t=a
    while t<=b: OHJ.append((w,T(t),11,f0+(f1-f0)*(t-a)/(b-a))); t+=.25
def kaiku(w,t,v): OHJ.append((w,T(t)-.004,91,v))              # kanavan osuus kaikuun
def matto(a,b,v=84):                                         # supersahan soinnut
    t=int(a)
    while t<b:
        u=t+1
        while u<b and HAR[u]==HAR[t] and u-t<8: u+=1
        for q in HAR[t][1]: S.append(('super@',T(t),(T(u)-T(t))*.97,q+(60 if q<6 else 48),v))
        t=u
def tarkka(a,b,v=74):                                       # pudotuksen soinnut basarien välissä
    for t in range(int(a),int(b)):
        for q in HAR[t][1]:
            for o in (0,12): S.append(('super@',T(t+.5),(T(1)-T(0))*.42,q+(60 if q<6 else 48)+o,v*(1 if o else .9)))
def portti(a,b,syv0,syv1):                                   # trance-portti: supersaha pätkii kuudestoistaosina, yhä syvemmin
    KUV=(1,0,1,1,0,1,1,0,1,0,1,1,0,1,1,1); i=0
    while a+i*.25<b: t=a+i*.25; s=syv0+(syv1-syv0)*(t-a)/(b-a); OHJ.append(('super@',T(t),7,1 if KUV[i%16] else 1-s)); i+=1
    OHJ.append(('super@',T(b),7,1))
def napsut(a,b,v0,v1):                                       # näppäily joka kolmannella kuudestoistaosalla
    i=0
    while a+i*.75<b-.01:
        t=a+i*.75; c=sorted(q+(60 if q<9 else 48) for q in HAR[int(t)][1]); c+=[x+12 for x in c]
        S.append(('naps@',T(t),.16,c[(0,2,4,1,3,5)[i%6]]+12,v0+(v1-v0)*(t-a)/(b-a))); i+=1
def aihe(a,b,v0,v1):                                         # partituurin hyppivä aihe, sovitettuna kulloiseenkin sointuun
    for t in range(int(a),int(b),4):
        c=sorted(q+(60 if q<6 else 48) for q in HAR[t][1]); m=[c[2],c[1],c[0],c[2]-12,c[0],c[1],c[2]]
        for i,p in enumerate(m): S.append(('vaski@',T(t+i*.5),(T(1)-T(0))*(.45 if i<6 else .95),p+12,v0+(v1-v0)*(t-a)/(b-a)))
def nostatus(x,l,loppu):                                     # x..x+l soinnut, sitten tahdit 51-58; loppu = pudotuksen isku
    y=x+l; h=x+l/2; k=x+l/4; e=loppu-1
    isku(x,PE,70)
    matto(x,e,92); suod('super@',x,h,.2,.42); suod('super@',h+.25,e,.42,.78); portti(h,y,.5,.95)
    napsut(k,e,34,112); aihe(h,y,44,104)
    for t in range(int(h),int(y),4): p=HAR[t][0]; S.append(('sid@',T(t),T(t+4)-T(t)-.03,p+(36 if p<8 else 24),40))
    haitsut(h,y,0,38); taputus(y-l/4,y,70)
    suod('happo@m',x,loppu-.1,.2,1)                          # kimalaisen suodatin aukeaa koko nostatuksen ajan
    S.append(('kohina@',T(h),T(e)-T(h),72,100)); suod('kohina@',h,e,.12,1)
    for w,v in (('super@',1),('drone@',1),('sarja@ly',1)): kaiku(w,x,v)
    potku(y,y+8,84); potku(y+8,y+12,84,.5); kiri(y,e,20,100)         # viimeisen iskun kimalainen soi yksin
# ---- jaksot. Hiljaiset kohdat ovat oikeasti hiljaisia ja pudotuksissa vuorottelevat täysi soitto ja pelkkä basari + basso
def arpt(t,v): OHJ.append(('arp@',T(t)-.004,11,v))
for w,v in (('sarja@ly',0),('super@',.6),('drone@',.6)): kaiku(w,0,v)
TAUKO|={A(14,1),A(22,1)}|{P(b,1) for P in (A,B) for b in (66,74,82)}|{B(44,1)}
potku(0,ALKU_-1,104); haitsut(8,ALKU_-1,46); basso(8,ALKU_,OFF,88); happo(0,ALKU_,.15,.8); arpt(0,.8)
isku(A(1),PE,92); isku(A(1),KI,112); nousu(A(5),A(6,1.75),18,84)                                 # kimalainen syöksyy yksin
potku(A(7),A(23),112); basso(A(7),A(15),OFF,104); haitsut(A(11),A(15),50); arpt(A(7),.4)           # basari ja basso
isku(A(15),PE,76); haitsut(A(15),A(23),64,34); taputus(A(15),A(23),80); basso(A(15),A(23),RUL,106); arpt(A(15),.75); matto(A(15),A(23),60); suod('super@',A(15),A(23),.25,.6)
isku(A(23),PE,70); matto(A(23),A(39),60); suod('super@',A(23),A(39),.15,.6); happo(A(23),A(39),.15,.85,90); haitsut(A(31),A(39),0,26); kaiku('drone@',A(23),1); kaiku('super@',A(23),1)
def kierros(P,n):
    kaiku('drone@',P(39),.4); arpt(P(39),.3)
    isku(P(39),KI,118); potku(P(39,1),P(50,2),112); basso(P(39),P(45),RUL,112); basso(P(45),P(50,2),OFF,108)   # bassosoolo, sitten hyppivä aihe
    haitsut(P(45),P(50,2),56); arpt(P(45),.7)
    nostatus(P(50,2),(N1,N2)[n-1],P(59))
    for w,v in (('super@',.4),('drone@',.25),('sarja@ly',0)): kaiku(w,P(59),v)
    OHJ.append(('super@',T(P(59))-.01,11,1)); arpt(P(59),1); potku(P(59),P(87),124)
    isku(P(59),PE,124); basso(P(59),P(67),RUL,116); haitsut(P(59),P(67),88,50); taputus(P(59),P(67),104); tarkka(P(59),P(67),92)    # pudotus
    basso(P(67),P(75),RUL,122); arpt(P(67),.2)                                                  # riisuttu: basari ja basso
    haitsut(P(71),P(75),50,30); taputus(P(71),P(75),70); arpt(P(71),.55)
    if n==2: happo(P(67),P(75),.2,.9,84); happo(P(75),P(87),.9,1,88)
    isku(P(75),PE,124); arpt(P(75),1); basso(P(75),P(87),RUL,120); haitsut(P(75),P(87),92,60); taputus(P(75),P(87),110); tarkka(P(75),P(87),98)
    for b in (66,74,82):
        for x,v in ((1,70),(1.25,82),(1.5,94),(1.75,108)): isku(P(b,x),VI,v)
    potku(P(87),P(91),112); basso(P(87),P(91),OFF,112); haitsut(P(87),P(89),50); arpt(P(87),.5)       # purku
kierros(A,1); kierros(B,2)
# ---- loppu
potku(B(91),B(95),104); arpt(B(91),.7); kaiku('drone@',B(91),1); kaiku('super@',B(99),1); kaiku('sarja@ly',B(95),1); happo(B(91),B(98),.8,.15,84); nousu(B(95),B(98,1.75),18,116)
isku(B(99),PE,120); isku(B(99),KI,124); matto(B(99),B(100,1),110); basso(B(99),B(99)+1,OFF,115); isku(B(101),KI,124); basso(B(101),B(101)+1,OFF,120)
# ---- pumppaus: säestys painuu basarin iskulla ja nousee takaisin ruutu ruudulta
# ---- drone: kimalainen yhtenä jatkuvana, liukuvana surinana; sävel poimitaan nopeasta kuviosta, sointuun kuuluva ensin, yksi iskua kohti
def drone(a,b,f0,f1,v=100):
    e=None; Q=[]
    for t in range(int(a),int(b)):
        c=[n[2] for n in NN if n[4]==0 and t-.01<=n[0]<t+.99]
        if not c: p=e or 57
        else: c=[x for x in c if x%12 in HAR[t][1]] or c; p=min((c[0]+12*k for k in range(-5,2) if 45<=c[0]+12*k<=66),key=lambda q:abs(q-(e or 57))+.3*abs(q-56))
        if p==e: Q[-1][1]=t+1
        else: Q.append([t,t+1,p])
        e=p
    for x,y,p in Q: S.append(('drone@',T(x),T(y)-T(x)+(.03 if y<b else -.02),p,v))
    t=T(a)
    while t<T(b):                                            # lentää: paikka, ja lähellä kirkkaampi kuin kaukana
        k=(t-T(a))/(T(b)-T(a)); OHJ.append(('drone@',t,10,lento(t)/127)); OHJ.append(('drone@',t,11,(f0+(f1-f0)*k)*(.86+.14*math.sin(t*2.1)))); t+=.06
drone(A(7),A(15),.42,.5); drone(A(15),A(23),.55,.7); drone(A(23),A(39),.35,.75)
drone(A(39),X1,.36,.5); drone(X1,A(59),.3,.85); drone(B(39),X2,.36,.5); drone(X2,B(59),.25,.85)
for P in (A,B): drone(P(59),P(67),.92,.92); drone(P(67),P(71),.36,.36); drone(P(71),P(75),.45,.85); drone(P(75),P(87),1,1); drone(P(87),P(91),.6,.4)
drone(B(91),B(99),.4,1); drone(B(99),B(101),1,.2)
for w,syv in (('drone@',.55),('arp@',.45),('super@',.3),('naps@',.5),('sid@',.4),('happo@',.5),('vaski@',.6),('kvintti@',.6)):
    for t in POT:
        for r_,x in ((0,0),(1,.1),(2,.35),(3,.6),(4,.8),(6,1)): OHJ.append((w,T(t)+r_*.02,7,syv+(1-syv)*x))
