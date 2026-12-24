# Osien asetukset. soit = (alkuisku, oikean käden soittimet, vasemman käden soittimet); soitin:valinnat, ks. sovitus.py (y ylin, l alin, s muut, P pitkä, K lyhyt, h korkea, m matala, f fortessa).
LARGO=('harppu:1.6 lasi:1.4 positiivi:1.2','harppu:1.6 lasi:1.1 positiivi:1.2'); ALLE=('rebec psalttari','gamba teorbi:l dulcimer:f:.7')
TEEMA=('skalmeija:P:h traverso:P:h:.8 bassogamba:P:m sackbut:P:m fiideli:K psalttari:K:.8','bassogamba:P:m sackbut:P:m teorbi:P:m skalmeija:P:h traverso:P:h:.8 gamba:K psalttari:K:.8')
SIVU=('skalmeija:.8 rebec:.8 luut:f','dulcimer:.8 gamba:.6'); ISO=('busine rebec:.6 luut:y','sackbut teorbi:l'); LOPUKE=('rebec psalttari fiideli:s','gamba teorbi:l dulcimer:f:.7')
M={
'1':dict(tempo={40.0:42,168.0:158,60.0:56},rit=8,alku=2.8,koru=.13,puhe=[('luuranko',.35,2,'Myrsky.')],soit=[(0,)+LARGO,(7,)+ALLE,(20,'skalmeija:y fiideli:s','gamba'),(24,)+LARGO,(31,)+ALLE,
  (48,'rebec luut','gamba bassogamba teorbi'),(80,)+TEEMA,(148,'busine:P:.7 rebec:P:.9 luut:P fiideli:K:.8','sackbut bassogamba'),(160,)+SIVU,(204,'rebec luut dulcimer:.7','sackbut teorbi'),(216,)+ISO,
  (245,'skalmeija fiideli:s','bassogamba teorbi'),(272,'traverso fiideli:s','gamba teorbi'),(296,)+LOPUKE,(352,'sackbut gamba','bassogamba teorbi'),(368,)+LARGO,(392,)+TEEMA,(480,'busine:.9 luut rebec:.8','sackbut dulcimer teorbi:l'),
  (532,'sackbut gamba','bassogamba'),(568,)+LARGO,(591,)+ALLE,(604,'skalmeija:y fiideli:s','gamba'),(608,)+LARGO,(632,'harppu luut gamba:P','bassogamba teorbi'),(672,'rebec luut dulcimer:.7','sackbut gamba'),(680,)+SIVU,
  (724,'rebec luut dulcimer:.7','sackbut teorbi'),(736,)+ISO,(765,'skalmeija fiideli:s','bassogamba teorbi'),(792,'traverso fiideli:s','gamba teorbi'),(816,)+LOPUKE,(872,'gamba positiivi','bassogamba teorbi'),(900,)+LARGO]),
'2':dict(tempo={60.0:46},rit=4,koru=.075,soit=[(0,'traverso:h:y fiideli:m positiivi:m gamba:s:h','bassogamba gamba positiivi'),(48,'fiideli positiivi krumm:y:.8','teorbi:.6'),(66,'skalmeija:y fiideli:s positiivi:.8','teorbi:.6 luut:h'),
  (87,'traverso','gamba harppu'),(90,'skalmeija:y fiideli:s','harppu gamba:.6'),(111,'fiideli positiivi krumm:y:.8','teorbi:.6'),(126,'traverso:h:y fiideli:m positiivi:m gamba:s:h','bassogamba gamba positiivi'),
  (150,'traverso:h:y fiideli:m positiivi:m gamba:s:h','harppu:K psalttari:K gamba:P'),(174,'fiideli positiivi krumm:y:.8','teorbi:.6'),(192,'skalmeija:y fiideli:s positiivi:.8','teorbi:.6 luut:h'),(213,'traverso','gamba harppu'),
  (216,'traverso:y skalmeija:y:.6 fiideli:s','harppu gamba:.6'),(237,'fiideli positiivi krumm:y:.8','teorbi:.6'),(264,'rebec:y fiideli:s harppu:K','gamba harppu:K'),(276,'traverso:h:y fiideli:m positiivi:m gamba:s:h','bassogamba gamba positiivi'),(291,'fiideli','bassogamba gamba')]),
'3':dict(tempo={116.0:90},rit=3,koru=.08,soit=[(0,'psalttari rebec:.8 dulcimer:f:.7','harppu gamba:.6 teorbi:l:f'),(B(34),'rebec luut dulcimer:.8','sackbut teorbi'),(B(43),'skalmeija rebec:.7 luut:f','dulcimer:.8 gamba:.5'),
  (B(67),'traverso skalmeija:.6','harppu gamba:.6'),(B(79),'rebec luut:f psalttari','dulcimer:.8 gamba:.6'),(B(91),'traverso','gamba'),(B(95),'psalttari rebec:.8 dulcimer:f:.7','harppu gamba:.6 sackbut:f:.7'),
  (B(110),'rebec luut dulcimer:.7','sackbut:.9 teorbi gamba:.6'),(B(151),'psalttari fiideli','harppu gamba:.6'),(B(169),'rebec psalttari dulcimer:f:.7','harppu gamba:.7 teorbi:l'),(B(199),'rebec luut:f psalttari','sackbut'),
  (B(215),'psalttari rebec:.8 dulcimer:f:.7','harppu gamba:.6 teorbi:l:f'),(B(246),'rebec luut dulcimer:.8','sackbut teorbi'),(B(271),'skalmeija rebec:.7 luut:f','dulcimer:.8 gamba:.5'),(B(295),'traverso skalmeija:.6','harppu gamba:.6'),
  (B(307),'rebec luut:f psalttari','dulcimer:.8 gamba:.6'),(B(319),'traverso','gamba'),(B(323),'psalttari rebec:.8 dulcimer:f:.7','harppu gamba:.6'),(B(350),'busine:P rebec luut:f psalttari','harppu gamba:.6 teorbi:l:f'),
  (B(359),'psalttari rebec:.8 dulcimer:f:.7','harppu gamba:.6 teorbi:l:f'),(B(385),'psalttari harppu','harppu gamba:.6')])}
# ==== KUORO JA LYOMAT
SOOLO=[]; YKSIN=('luuranko',1.26,.8,1.4,2,.05,0,0)
def yksin(t,txt,kest,sav,g=0):                              # resitatiivi yhdelle äänelle
    syl=[]
    for w in txt.split():
        if w=='+': syl.append('+'); continue
        x=w.split('-'); syl+=[' '+x[0]]+x[1:]
    K=[float(x) for x in kest.split()]; P=savelet(sav); assert len(K)==len(P)==len(syl),(txt,len(K),len(P),len(syl))
    for i,s in enumerate(syl):
        if s=='+': syl[i]=re.findall('[aeiouyäö]',''.join(syl[:i]))[-1]
    z=[]; u=t
    for s,k,p in zip(syl,K,P): z.append((s,p,T(u+k)-T(u))); u+=k
    s,p,d=z[-1]; z[-1]=(s,p,d*.9)
    if not SOOLO: SOOLO.append((YKSIN,[]))
    SOOLO[0][1].append((T(t),g,z))
def k(s): return savelet(s)
if OSA=='1':
    laula(2,'sy-väl-lä','1 1 2.8',-6,svl=k('c#4 e4 a4')); laula(26,'i-sä-si','1 1 2.8',-6,svl=k('e4 g4 c5'))
    KELLO='din don din don kel-lo soi'
    for t,b,s in ((80,'d3 f3 a3 d4','a4 ab4 a4 bb4 a4 a4 a4'),(96,'e3 g3 c#4 e4','a4 ab4 a4 bb4 a4 a4 a4'),(392,'f#3 a3 c#4 f#4','c#5 c5 c#5 d5 c#5 c#5 c#5'),(408,'ab3 b3 f4 ab4','c#5 c5 c#5 d5 c#5 c#5 c#5')):
        laula(t,'myrs-ky saa-puu','2 1 1 2.5',2,osat='TB',svl=k(b)); laula(t+7,KELLO,'1 1 1 1 1 2 1.8',-3,osat='SA',svl=k(s))
    for o in (0,520):
        laula(217+o,'kuu-le kel-lon-ään','1 4 1 1 .9',1,yla='a3 bb3 a3 ab3 a3' if not o else 'd4 eb4 d4 c#4 d4'); laula(225+o,'kuu-le me-ren ään','1 4 1 1 .9',1,yla='a4 bb4 a4 ab4 a4' if not o else 'd4 eb4 d4 c#4 d4')
        laula(233+o,'hel-miks muut-tui sil-mät kir-kaat','1 3 1 3 1 1 1 1.8',2,yla='a4 bb4 b4 c5 c#5 d5 e5 f5' if not o else 'd5 d5 d5 d5 d5 g4 a4 bb4')
    laula(368,'luis-taan syn-tyi','2 1 1 3.6',-5,svl=k('d4 f#4 a4 d5')); laula(376,'ko-ral-lei-ta','2 1 1 3.6',-5,svl=k('f#4 a4 eb5 f#5')); laula(384,'hel-miks sil-mät','2 1 1 3.6',-4,svl=k('bb4 c#5 f#5 bb5'))
    laula(570,'sy-väl-lä','1 1 2.2',-6,svl=k('c#4 e4 a4')); laula(610,'i-sä-si','1 1 3.6',-6,svl=k('e4 g4 c5'))
    yksin(574.5,'ei mi-kään hä-nes-tä + ka-to-a','.5 .5 .5 1 2 .88 .12 1 1 .9','a4 a4 bb4 a4 g4 e5 d5 d5 c#5 c#5')
    yksin(583,'vaan me-ri muut-taa kai-ken','1 1.5 .5 1.5 .5 1 .9','e5 e5 g4 bb4 a4 g4 f4')
    yksin(616,'kel-lo-ja soit-taa nei-dot me-ren','2 1.75 .25 1 1.5 .5 .5 .5 1.4','c#5 c#4 c#4 c4 bb3 g4 g4 ab4 bb4'); yksin(625.5,'kuu-le ne soi-vat','.5 1 .5 .5 3.4','bb4 c#5 c5 g4 ab4')
    laula(900,'din don','3.8 7',-3,yla='d5 d5')
    for t in (80,96,112,120,128,136,144,148,152,156,392,408,424,432,440,448,456,464): pam(t)
    for t in (60,64,68,72): pam(t,.8)
    for a,b in ((52,60),(144,160),(464,480)): jyrina(a,b,30,92)
    for t in (218,226,234,238,241,738,746,754,758,761): pam(t,.95); 
    for t in range(484,532,4): pam(t+2,.75) if (t-484)//4%4!=3 else 0
    for t in (664,666,668,670): pam(t); lyo('nakkarat',T(t),38,100)
    for n in NN:
        if 872<=n[0]<900 and n[4]==0 and n[1]<.9: lyo('nakkarat',T(n[0]),n[2] if n[2]>=36 else n[2]+12,46 if (n[0]*2)%8 else 60,.3)
    lyo('kello',T(368)-1.2,50,50,4); lyo('kello',T(904),38,54,6); lyo('kello',.1,38,46,4)
if OSA=='2':
    for o,a,b,c,d in ((0,'oi','vii-den','sy-len','sy-vyy-des-sä i-sä-ni nuk-kuu'),(126,'oi','luis-taan','kas-voi','ja sil-mis-tään-kin tu-li hel-met')):
        laula(o,a,'2.8',-5,yla='bb4'); laula(o+5,b,'1 2.7',-5,yla='bb4 a4'); laula(o+11,c,'1 2.7',-5,yla='c5 d5'); laula(o+17,d,'1 1 .5 .5 .5 .5 1 2 2.6',-4,yla='f5 f5 eb5 d5 c5 c5 bb4 a4 bb4')
    laula(51,'kel-lot soi-vat taas','1 1 1 1 1',-6,yla='eb4 d4 c#4 c#4 d4'); laula(177,'kel-lot soi-vat taas','1 1 1 1 1',-6,yla='f4 eb4 d4 d4 eb4')
    for n in NN:                                            # pianon rumpukuviot patarummuille
        if n[4]==0 and n[1]<=.51 and n[2]<56 and (48<=n[0]<87 or 111<=n[0]<126 or 174<=n[0]<213 or 237<=n[0]<264) and (n[1]<.2 or 'stacc' in n[3]): lyo('nakkarat',T(n[0]),n[2] if n[2]>=38 else n[2]+12,74*dyn(n[0])*(1.25 if n[1]>.2 else .85),.3)
if OSA=='3':
    KELLO='din don din don kel-lo soi'
    for b,g in ((9,-4),(17,-5),(223,-4),(359,-4),(367,-2)): laula(B(b),KELLO,'1.5*6 2.6',g,yla='bb4 g4 e4 f4 d4 c#4 d4')
    laula(B(231),'din don din don soi','1.5*4 2.6',-4,yla='bb4 g4 eb4 c4 d4'); laula(B(385),'vii-den sy-len sy-vyy-dess','1.5*6 5',-6,yla='d4 c#4 d4 c#4 d4 c#4 d4')
    for b in (15,23,27,30,31,32,33,34,38,39,40,41,42,229,243,244,245,246,250,251,252,253,254,258,259,260,261,262,266,267,268,269,270): pam(B(b),.75)
    for b in list(range(51,57))+list(range(111,150,2))+list(range(279,284))+[199,350,352,354,356]: pam(B(b),.8)
    jyrina(B(145),B(150),40,90); jyrina(B(346),B(350),24,80)
