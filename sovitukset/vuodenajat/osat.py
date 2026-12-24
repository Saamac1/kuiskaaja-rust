# Osien asetukset: q = tempot (isku, neljäsosaa/min), dyn = (tahti, voima) tai ('@isku', voima), soit = stemma -> [(soitin, voima, siirto, valinnat)],
# poik = poikkeukset (stemma, tahdit), laulu = (isku, sonetin säe suomalaisittain äännettynä, tavujen kestot, {g dB, s lähdestemma, osat, uni sävelet}).
JOUSET={'solo':[('rebec',1,0),('luut',.5,0,'n')],'v1':[('rebec',1,0),('psalttari',.8,0,'n')],'v2':[('fiideli',1,0)],'va':[('gamba',1,0)],'vc':[('bassogamba',1,0),('teorbi',.9,0)]}
TASO0={'solo':-30,'v1':-33.5,'v2':-34.5,'va':-35,'vc':-34,'ko':-39,'luut@solo':-41,'psalttari@v1':-41,'teorbi@vc':-34}
def T_(**k): d=dict(TASO0); d.update({a.replace('__','@'):b for a,b in k.items()}); return d
def B(b,x=0): return tahti(b)+x
IAMBI='1 2 1 2 1 2 1 2 1 2 2'
M={}
# ================================================================ KEVÄT
def kevat1():
    jatko(1,b1=13); jatko(1,b0=27,b1=43); jatko(1,b0=56,b1=58); jatko(1,b0=66,b1=70); jatko(1,b0=76)
    for b in (44,46): jyrina(B(b),B(b,3.6),50,100); sota(B(b),96)
    for b,x in ((45,1),(45,3),(47,2)): sota(B(b,x),118)
    for b,x in ((48,0),(49,2),(51,0),(52,0),(53,0),(54,0),(54,2),(55,0)): sota(B(b,x),84); jyrina(B(b,x),B(b,x+1.6),70,46)
    for a,b in ((0,13),(27,30),(76,78)):
        for k in range(a,b+1): lyo('tiuut',T(B(k)) if k else 1,96,58 if k else 0); lyo('tiuut',T(B(k,2)),96,46) if k else 0
LINNUT=[('nokka',1,0)]
M['spring1']=dict(q=[(0,104)],rit=4,alku=2.6,haent=2.5,puhe=[('luuranko',.35,2,'Kevät.')],
 dyn=[(1,1),('@12.5',.62),('@24.5',1),('@38.5',.6),('@50.5',.8),('@110',1),(31,.58),(40,.6),('@160',1),(44,.95),(47,.9),(59,.72),(66,1),(70,.85),(76,1),('@315',.6)],
 soit=JOUSET,taso=T_(nokka__solo=-31,luuhuilu__v1=-34,traverso__v2=-34,traverso__v1=-37,tiuut__ly=-46),lisa=kevat1,
 poik=[('solo',14,26,LINNUT),('v1',15,27,[('luuhuilu',1,0)]),('v2',14,27,[('traverso',1,0)]),
  ('solo',59,65,LINNUT),('v1',59,65,[('luuhuilu',1,0)]),('v2',59,65,[('traverso',1,0)]),('v1',31,39,[('traverso',1,0),('psalttari',.9,0,'n')])],
 laulu=[(0,'tsun-te la pri-ma-ve-ra e fe-sto-set-ti la sa-lu-tan lau-tsei kon lje-to kan-to','.5*5 1.5 .5 .5*4 1.5 .5 .5*7 .5 2 1.5'),
  (24,'tsun-te la pri-ma-ve-ra e fe-sto-set-ti la sa-lu-tan lau-tsei kon kan-to','.5 .5*5 1 .5 .5*5 1 .5 .5 1 .5 .5 1.5 1'),
  (120.5,'e i fon-ti a-lo spi-rar de sef-fi-ret-ti','1*13',{'g':-5}),(133.5,'kon dol-tse mor-mo-ri-o skor-ro-no in-tan-to','1*12 2',{'g':-5}),
  (172.5,'ven-gon ko-pren-do ler di ne-ro a-man-to','1*4 2 1*7',{'g':1,'uni':[71]*9+[69,69,68]}),
  (188.5,'e lam-pi','1*3',{'g':1}),(194.5,'e tuo-ni','1*3',{'g':1}),(200.5,'a dan-nun','1*3',{'g':1}),(204.5,'tsar-la e','1*3',{'g':1}),(208.5,'let-ti','2 1',{'g':1}),
  (220,'in-di ta-tsen-do kue-sti lau-tsel-let-ti tor-nan di nuo-vo al kan-to','.5 .5*5 1 .5 .5 1 .5 .5 1 .5 .5 1 .5 2 1'),
  (300.5,'tor-nan di nuo-vo al lor ka-no-ro in-kan-to al lor ka-no-ro in-kan-to','.5*5 1 .5 .5*5 1 .5 .5 1 .5*3 1 1'),
  (322.5,'al lor ka-no-ro in-kan-to','.5*6 1 2',{'g':-5})])
def kevat2():
    for b in range(2,39): n('harppu@ko',T(B(b)),1.4,sorted(49+((x-49)%12) for x in (sointu(B(b),B(b,3))[0] or [1]))[0],50)
M['spring2']=dict(q=[(0,44)],rit=4,dyn=[(1,.62)],
 soit={'solo':[('fiideli',1,0)],'v1':[('traverso',.8,0)],'v2':[('fiideli',.8,0)],'va':[('krumm',1.25,0,'l')]},taso=T_(solo=-30,traverso__v1=-39,fiideli__v2=-38,krumm__va=-38,ko=-38),lisa=kevat2,
 laulu=[(5,'e kuin-di sul fjo-ri-to a-me-no pra-to','1 2 1 2 1 2 .5 .5 2 1 2 2',{'s':'solo','osat':'SAT','g':-6}),(41,'al ka-ro mor-mo-ri-o di fron-de e pjan-te','1 2 1 2 1 1 1 1 2 .5 .5 2 2',{'s':'solo','osat':'SAT','g':-6}),
  (77,'dor-mel ka-prar kol fi-do kan a la-to',IAMBI,{'s':'solo','osat':'SAT','g':-6}),(104,'dor-mel ka-prar',"1 2 1 3",{'s':'solo','osat':'SAT','g':-9})])
def kevat3():
    jatko(1.5,b1=12,koko=0); jatko(1.5,b0=22,b1=34,koko=0); jatko(1.5,b0=58,b1=71,koko=0); jatko(1.5,b0=79,koko=0)
    for a,b in ((1,12),(58,61),(79,83)):
        for k in range(a,b+1):
            for x,v in ((0,74),(1,40),(1.5,56),(3,66),(4,38),(4.5,52),(5.5,40)): lyo('tiuut',T(B(k,x)),96,v*dyn(B(k)))
M['spring3']=dict(q=[(0,118)],rit=6,dyn=[(1,1),(4,.6),('@40.5',1),(10,.7),(13,.85),(22,1),(25,.62),(29,1),(35,.85),(48,.7),('@345',1),(62,.95),(71,.72),(79,1),('@514.5',.6)],
 soit={**JOUSET,'vc':[('liira',.85,0),('bassogamba',1,0),('teorbi',.9,0)],'va':[('gamba',1,0),('liira',.6,0)]},taso=T_(liira__vc=-41,liira__va=-43,tiuut__ly=-44),lisa=kevat3,
 laulu=[(0,'di pa-sto-ral sam-po-njal suon fe-stan-te dan-san nin-fe e pa-stor','1 .5 1 .5 1.5 1 .5 1 .5 1.5 3 1 .5 .75 .25 .5 1.5 1.5'),
  (18,'nel tet-to a-ma-to di pri-ma-ve-ra al-la-pa-rir bril-lan-te','1 .5 .5 .5 .5 3 1 .5 1 .5 1.5 1 .5 1 .5 1 .5 1.5',{'g':-3}),
  (345,'dan-san nin-fe e pa-stor nel tet-to a-ma-to dan-san nin-fe e pa-stor','1 .5 .5 .5 .5 1.5 1.5 1 .5 .5 .5 .5 3 1 .5 .75 .25 .5 1.5 1.5'),
  (471,'dan-san nin-fe e pa-stor nel tet-to a-ma-to','1 .5 .5 .5 .5 1.5 1.5 1 .5 .5 .5 .5 3'),
  (504,'di pri-ma-ve-ra bril-lan-te','1 .5 1.5 1.5 1.5 1.5 1.5 1.5'),(516,'di pri-ma-ve-ra al-la-pa-rir bril-lan-te','1.5 1.5 1 .5 1.5 1 .5 1 .5 1.5 1.5 5',{'g':-3})])
# ================================================================ KESÄ
def kesa1():
    for a,b in ((90,109),(155,173)):
        for k in range(a,b+1):
            if (k-a)%2==0: sota(B(k),104)
            lyo('nakkarat',T(B(k,.5)),43,64); lyo('nakkarat',T(B(k,1)),43,74)
    jyrina(B(88),B(90),24,90); jyrina(B(153),B(155),20,96); jyrina(B(170),B(174),80,112); sota(B(174),124)
    jatko(.5,b1=30); jatko(1,b0=31,b1=51); jatko(.5,b0=52,b1=58); jatko(1.5,b0=59,b1=77); jatko(.75,b0=90,b1=109); jatko(.5,b0=110,b1=115); jatko(1.5,b0=116,b1=154,g=.8)
M['summer1']=dict(q=[(0,44),(45,126),(129,44),(138.5,56),(168,64),(186,88),(216,46),(225,50),(283.5,84)],rit=1.5,alku=2.6,puhe=[('luuranko',.35,2,'Kesä.')],
 dyn=[(1,.66),(31,1),(52,.6),(59,.85),(78,.66),(82,.52),(84,.62),(86,.5),(90,1.08),(110,.62),(116,.9),(155,1.1)],
 soit=JOUSET,taso=T_(traverso__solo=-30,luuhuilu__solo=-31,traverso__v1=-36,traverso__v2=-38,laatat__solo=-37),lisa=kesa1,
 poik=[('solo',31,51,[('rebec',1,0),('laatat',.9,0)]),('solo',59,71,[('traverso',1,0)]),('solo',72,77,[('luuhuilu',1,0)]),('v1',78,89,[('traverso',1,0)]),('v2',78,89,[('traverso',1,0)]),
  ('v1',1,30,[('rebec',1,0)]),('solo',1,30,[('fiideli',1,0)]),('v1',110,115,[('rebec',1,0)]),('solo',110,115,[('fiideli',1,0)])],
 laulu=[(.5,'sot-to','.5*2',{'g':-4}),(2,'du-ra','.5*2',{'g':-4}),(3.5,'sta-tson','.5*2',{'g':-4}),(5,'dal so-le','.5 .5 1',{'g':-4}),(7.5,'a-tse-sa','.5*3',{'g':-4}),
  (9,'lan-gue luom lan-guel gre-tse','1 .5 1 1 .5 .5 .5',{'g':-4}),(15,'e dar-de il pi-no','1.5 .5 .5 .5 1.5 3',{'g':-4}),
  (113,'sjol-je il kuk-ko la vo-tse','1.5 .5 1 2 3 2 2 3',{'g':0}),
  (129.5,'e to','.5*2',{'g':-4}),(131,'sto in','.5*2',{'g':-4}),(132.5,'te-sa','.5 .75',{'g':-4}),(134,'kan-ta','.5*2',{'g':-4}),(135.5,'la tor','.5*2',{'g':-4}),(137,'to-rel-la','.5 .5 1',{'g':-4}),
  (168,'sef-fi-ro dol-tse spi-ra','1.5*6 3',{'g':-5}),
  (186,'ma kon-te-sa muo-ve bo-re-a im-prov-vi-so al suo vi-tsi-no','1.5*7 .75 .75 1.5*8 3',{'g':1}),
  (283.5,'te-me fje-ra bo-ra-ska el suo de-sti-no','1.5*8 3*2 1.5 3',{'g':1})])
def kesa2():
    for a,b in ((10,16),(30,36),(60,66),(76,82)):
        jyrina(a,a+4.6,70,116); sota(a,112); sota(a+2,100); sota(a+4,120)
M['summer2']=dict(q=[(0,42),(10,104),(15,42),(30,104),(35,42),(60,104),(65,42),(76,104),(81,42)],rit=4,
 dyn=[(1,.62),('@10',1.1),('@15',.6),('@30',1.1),('@35',.62),('@60',1.1),('@65',.6),('@76',1.1),('@81',.55)],soit={**JOUSET,'solo':[('rebec',1.15,0)],'v1':[('fiideli',1,0)],'v2':[('jouhikko',.8,0)]},taso=T_(v1=-37,v2=-39),lisa=kesa2,
 laulu=[(0,'tol-je al-le mem-bra las-se il suo ri-po-so','1 .5 .5 1 1 1 1 .5 .5 .5 .5 1 1',{'g':-5}),
  (16,'il ti-mo-re de lam-pi e tuo-ni fje-ri','1 1 1 1 1 1.5 .5 1 1 1 2 2',{'g':-5}),
  (36,'e de mo-ske mos-so-nil stuol fu-rjo-so','2 2 2 2 2 2 2 2 2 2 3',{'g':-5}),
  (66,'il stuol fu-rjo-so','2 2 2 2 1.5',{'g':-7})])
def kesa3():
    for a,b in ((1,4),(6,9),(120,120)):
        for k in range(a,b+1): sota(B(k),110); lyo('nakkarat',T(B(k,1)),43,78); lyo('nakkarat',T(B(k,2)),43,78)
    for a,b in ((11,20),(55,66),(121,129)):
        for k in range(a,b+1): lyo('nakkarat',T(B(k)),43,104); lyo('nakkarat',T(B(k,1)),43,66); lyo('nakkarat',T(B(k,2)),50,72); (k-a)%2==0 and sota(B(k),96)
    for a,b in ((21,28),(41,41),(70,73),(85,97),(101,113)): 
        for k in range(a,b+1): lyo('nakkarat',T(B(k)),43,96); lyo('nakkarat',T(B(k,2)),43,66); (k-a)%4==0 and sota(B(k),92)
    jyrina(B(127),B(130),70,118); sota(B(130),126); jatko(1.5,b0=11,b1=30,g=1.1); jatko(1.5,b0=42,b1=48); jatko(1.5,b0=55,b1=73); jatko(1.5,b0=85,b1=97); jatko(1.5,b0=101)
    for b in (121,122,123,124,125,126): c,_=sointu(B(b),B(b,3)); [n('busine@x',T(B(b)),1.05,p,92) for p in sorted({57+((x-57)%12) for x in c})]
    c=[7,10,2]; [n('busine@x',T(B(130)),2,p,104) for p in (55,62,67,74)]
M['summer3']=dict(q=[(0,146)],rit=3,dyn=[(1,1.08),(31,.95),(40,.85),(55,1.05),(74,.85),(85,1),(98,.85),(101,1.05),(116,.9),(120,1.12)],soit=JOUSET,taso=T_(busine__x=-35),lisa=kesa3,
 laulu=[(0,'a ke pur trop-po i suoi ti-mor son ve-ri','1 1 1 1 .5 .5 1 1 1 1 1 1.5',{'g':1,'uni':[67,67,67,65,65,65,65,63,63,63,62,62]}),
  (15,'tuo-na e ful-mi-nal tsel e gran-di-no-so','.5 .5 1 1 1 1 1 1 1 1 1 1.5' ,{'g':1,'uni':[74,74,74,74,72,72,72,70,70,70,69,69]}),
  (30,'tron-kail ka-po al-le spi-ke a gra-njal-te-ri','2 2 2 2 2 2 2 2 2 3 3 3 2.5',{'g':1}),
  (162,'a ke pur trop-po i suoi ti-mor son ve-ri','3 3 3 3 1.5 1.5 3 1.5 1.5 3 3 3',{'g':0}),
  (357,'tron-kail ka-po al-le spi-ke a gra-njal-te-ri','1.5 1.5 3 3 3 3 3 3 3 2 2 2 3',{'g':1.5})])
# ================================================================ SYKSY
def tanssi(a,b,v=1):
    for k in range(a,b+1):
        for x,p,g in ((0,60,84),(1,72,44),(1.5,72,44),(2,60,70),(3,72,50),(3.5,72,40)): lyo('tiuut',T(B(k,x)),96,g*.6*v*dyn(B(k)))
        for x,g in ((0,84),(2,64),(3,46)): lyo('nakkarat',T(B(k,x)),50,g*v*dyn(B(k))*.8,.3)
def syksy1():
    tanssi(1,12); tanssi(28,31); tanssi(57,66); tanssi(106,114); jatko(1,b1=13); jatko(1,b0=27,b1=31); jatko(1,b0=57,b1=69); jatko(1,b0=77,b1=88); jatko(1,b0=106); jatko(2,b0=33,b1=56,koko=0); jatko(2,b0=89,b1=105,osat=0,soitin='harppu',strum=.09)
M['autumn1']=dict(q=[(0,110),(352,64),(420,120)],rit=3,alku=2.6,puhe=[('luuranko',.35,2,'Syksy.')],
 dyn=[(1,1),(4,.62),(7,1),('@41',.62),(14,.85),(17,.6),(20,.9),(24,.6),('@106',1),(30,.62),(32,.85),(57,1),('@257',.62),(68,.8),('@306',1),(88,.8),(89,.58),(95,.48),(106,1.02),('@449',.62)],
 soit={**JOUSET,'v2':[('fiideli',1,0),('dulcimer',.7,0)]},taso=T_(dulcimer__v2=-42,krumm__solo=-34,harppu__ko=-38,positiivi__va=-41,traverso__v1=-38),lisa=syksy1,
 poik=[('solo',14,19,[('rebec',1,0),('krumm',.7,0)]),('solo',20,26,[('rebec',1,0),('krumm',.7,0)]),('v1',89,105,[('fiideli',.9,0)]),('v2',89,105,[('fiideli',.9,0)]),('va',89,105,[('gamba',.9,0)]),('solo',89,105,[('fiideli',1,0)])],
 laulu=[(0,'tse-le-bral vil-la-nel kon bal-li e kan-ti del fe-li-tse rak-kol-to','.5*4 1 .5 .5 .5*4 1 .5 .5 .5 .5 .5 .5 1'),
  (12,'il bel pja-tse-re il bel pja-tse-re il bel pja-tse-re','.5*4 2 .5*4 2 .5*3 .5 1',{'g':-4}),
  (24,'del fe-li-tse rak-kol-tol bel pja-tse-re del fe-li-tse rak-kol-tol bel pja-tse-re','.5*4 1 .5 .5 .5*3 1.5 .5 .5 .5 .5 1 .5 .5 1 2 2 1',{}),
  (224,'e del li-kuor di bak-ko a-tse-si tan-ti e del li-kuor di bak-ko a-tse-si tan-ti','.5*4 1 .5 .5 .5*4 1 1 .5*10 1.5'),
  (248,'e del li-kuor di bak-ko a-tse-si tan-ti','.5*11 1.5'),
  (356,'fi-ni-sko-no kol son-nol lor go-de-re','2*10 4',{'g':-6}),(388,'il lor go-de-re','4 4 4 4 12',{'g':-8}),
  (420,'tse-le-bral vil-la-nel kon bal-li e kan-ti del fe-li-tse rak-kol-to','.5*4 1 .5 .5 .5*4 1 .5 .5 .5 .5 .5 .5 1'),
  (432,'del fe-li-tse rak-kol-tol bel pja-tse-re il bel pja-tse-re','.5*4 1 .5 .5 .5*3 1.5 .5 .5 2 2 1'),
  (456,'il bel pja-tse-re','.5 .5 .5 .5 2',{'g':-3})])
def syksy2():                                              # cembalon paikalla harppu murtaa soinnut
    t=0.
    while t<LOPPU-3:
        c,b=sointu(t,t+3); c=c or [2]; H=sorted(50+((x-50)%12) for x in c); H+= [p+12 for p in H]; H=H[:6]
        for i in range(6): n('harppu@ko',T(t+i*.5),1.6,H[i%len(H)] if i<4 else H[(6-i)%len(H)],64 if i==0 else 50)
        t+=3
M['autumn2']=dict(q=[(0,56)],rit=6,dyn=[(1,.6),(32,.55),(36,.48),(41,.42)],soit={'solo':[('fiideli',.8,0)],'v1':[('lasi',.9,0),('fiideli',.8,0)],'v2':[('fiideli',1,0)],'va':[('gamba',1,0)],'vc':[('bassogamba',1,0)]},
 taso=T_(ko=-36,lasi__v1=-40,solo=-35,v1=-36,v2=-36),lisa=syksy2,
 laulu=[(14,'fa ko-njun tra-la-si e bal-li e kan-ti','1 2 1 2 1 1 1 2 .5 .5 2 2',{'g':-6}),(41,'la-ria ke tem-pe-ra-ta da pja-tse-re',IAMBI,{'g':-6}),
  (65,'e la sta-tson kin-vi-ta tan-ti e tan-ti','1 2 1 2 1 2 1 2 .5 .5 2 2',{'g':-6}),(92,'dun dol-tsis-si-mo son-no al bel go-de-re','1 2 1 2 1 2 .5 .5 2 1 5 3',{'g':-7})])
def jahti(a,b):
    for k in range(a,b+1): lyo('nakkarat',T(B(k)),43,100); lyo('nakkarat',T(B(k,.5)),50,56); lyo('nakkarat',T(B(k,1)),50,62)
def syksy3():
    for a,b in ((1,13),(22,29),(42,48),(69,75),(97,103),(116,122),(146,153),(154,157)): jahti(a,b)
    jatko(.5,b1=29); jatko(.5,b0=42,b1=58,koko=0); jatko(.5,b0=69,b1=76); jatko(.5,b0=97,b1=104); jatko(.5,b0=116,b1=122); jatko(.5,b0=140)
    for a,b in ((84,85),(94,95)): jyrina(B(a),B(b+1),70,110); sota(B(a),122); sota(B(b),112)                              # pyssyt
    for k in (82,83,92,93): sota(B(k),108)
    for k in range(127,136): jyrina(B(k),B(k+1),34,48,.1) if k%2 else 0
    sota(B(140),90)
TORVI=[('busine',1,0),('rebec',.6,0)]
M['autumn3']=dict(q=[(0,82),(189,72),(211,82)],rit=2,dyn=[(1,1),(18,.65),(22,1),(30,.92),(76,.88),(82,1),(97,1),(105,.88),(116,1),(123,.9),(136,.7),('@211.5',1),(144,.7),(146,1),(154,1.05)],
 soit=JOUSET,taso=T_(busine__solo=-33,busine__v1=-38,sackbut__v2=-39),lisa=syksy3,
 poik=[(s,a,b,L) for a,b in ((1,29),(42,48),(69,76),(97,104),(116,122),(146,157)) for s,L in (('v1',[('rebec',1,0),('busine',.8,0)]),('v2',[('fiideli',1,0),('sackbut',.8,0)]))]+[('solo',30,41,TORVI),('solo',49,58,TORVI)],
 laulu=[(0,'i kat-tsa-tor al-la no-val-ba a kat-tsa','.5*8 .25 .25 .5 1'),(6,'kon kor-ni skjop-pi e ka-ni e-sko-no fuo-re','.5*4 .25 .25 .5 .5 .25 .25 .5 .5 1' ),
  (31.5,'i kat-tsa-tor al-la no-va kat-tsa','.5*9 1'),(61.5,'kon kor-ni skjop-pi e ka-ni e-sko-no fuo-re','.5*4 .25 .25 .5 .5 .25 .25 .5 .5 1'),
  (103.5,'e-sko-no fuo-re kon kor-ni skjop-pi e ka-ni','.5*4 1 .5*4 .25 .25 .5 1'),
  (124.5,'gran ru-mo-re','.75*4',{'g':1}),(139.5,'de skjop-pi','.75 .75 1.5',{'g':1}),
  (144,'fud-tse la bel-va e se-guon la trat-tsa','.5*3 .5 .25 .25 .5 .5 .5 .5 1'),
  (172.5,'fe-ri-ta mi-nat-tsa fe-ri-ta mi-nat-tsa','.5*11 1'),
  (189,'lan-gui-da di fud-tsir mop-pres-sa muo-re','1.5*8 1.5 1.5 2',{'g':-4}),
  (217.5,'mop-pres-sa muo-re mop-pres-sa muo-re','.5*3 1.5 1.5 .5*3 1.5 1.5'),(229.5,'op-pres-sa muo-re','.5*3 3 1.5',{'g':1})])
# ================================================================ TALVI
def talvi1():
    for t in range(0,88): n('luut@x',T(t/2),.1,84+(t*5)%7,30+t*.35)   # hampaat kalisevat
    for a in (86,90,94,98,220,224,228,232):                          # jalkojen tömistys
        for k in range(8): lyo('nakkarat',T(a+k*.25),43,96 if k%2==0 else 62,.2)
        sota(a,90)
    for t in [236+k/4 for k in range(48)]: lyo('nakkarat',T(t),43,66+(t-236)*3.5,.2)
    for a in (236,238,240,242,244,246,248): sota(a,100+(a-236)*2)
    for k in range(144): n('luut@x',T(184+k*.25),.08,86+(k*3)%8,(54 if k%4==0 else 38))
    jatko(1,b0=12,b1=22,koko=0); jatko(1,b0=22,b1=46); jatko(1,b0=56)
M['winter1']=dict(q=[(0,82)],rit=4,alku=2.6,puhe=[('luuranko',.35,2,'Talvi.')],dyn=[(1,.5),(4,.62),(6,.75),(8,.85),(10,.98),(12,.95),(19,.85),(20,.95),('@86',1.08),(28,.85),(47,.62),(56,1.12)],
 soit={**JOUSET,'vc':[('bassogamba',1,0),('teorbi',.9,0)]},taso=T_(luut__x=-43,psalttari__v2=-41,nokka__solo=-39),lisa=talvi1,
 poik=[(s,1,11,L) for s,L in (('v1',[('rebec',.9,0,'l'),('psalttari',1,0,'n')]),('v2',[('fiideli',.9,0,'l'),('psalttari',1,0,'n')]),('va',[('gamba',.9,0,'l')]),('vc',[('bassogamba',.8,0,'l'),('teorbi',.8,0)]))]+[('solo',12,18,[('rebec',1,0),('nokka',.8,0)])],
 laulu=[(24,'a-tsa-tsa-to tre-mar tra ne-vi al-tsen-ti','2*9 1 1 1',{'g':-3}),
  (50,'al se-ve-ro spi-rar','.5*4 1 1'),(60,'dor-ri-do ven-to','1*5'),
  (86,'kor-rer bat-ten-do i pje-di o-nji mo-men-to','1*4 .5 .5 1 .5 .5 1 2 2 2.5'),
  (184,'e pel so-ver-kjo tsel bat-ter i den-ti e pel so-ver-kjo','2*11 2 2 2 2 4',{'g':-5}),
  (220,'e pel so-ver-kjo tsel bat-ter i den-ti','1*8 2 4 2',{'g':1}),(236,'bat-ter i den-ti i den-ti','2 2 2 1 1 2 2 4',{'g':1.5})])
def talvi2():
    for k in range(8,136): 
        c,_=sointu(k/2,k/2+.5); 
        if k%2 and c: n('malja@x',T(k/2),.5,84+((c[k//2%len(c)])%12),44)
M['winter2']=dict(q=[(0,44)],rit=5,dyn=[(1,.8),(16,.7),(17,.62)],soit={'solo':[('traverso',1,0)],'v1':[('harppu',1,0),('psalttari',.8,0)],'v2':[('harppu',.9,0),('psalttari',.8,0)],'va':[('gamba',1,0)],'vc':[('teorbi',1,0),('bassogamba',.6,0,'l')]},
 taso=T_(solo=-32,harppu__v1=-37,harppu__v2=-38,psalttari__v1=-42,psalttari__v2=-43,va=-38,teorbi__vc=-34,malja__x=-43),lisa=talvi2,
 laulu=[(0,'pas-sar al fo-koi di kue-ti e kon-ten-ti','.5*5 1 .5 .5 .5 .5 1 1.5',{'s':'solo','g':0}),
  (8,'i di kue-ti e kon-ten-ti','1 1 1 .5 .5 1 1 1.5',{'s':'solo','g':-2}),
  (32,'men-tre la pjod-tsa fuor ban-ja ben tsen-to','.5*5 1 .5 1 .5 1 1.5',{'s':'solo','g':0}),(40,'fuor ban-ja ben tsen-to','.5 .5 .5 1 1 1',{'s':'solo','g':-2}),
  (56,'kue-ti e kon-ten-ti','1 .5 .5 2 2 4',{'s':'solo','g':-4})])
def talvi3():
    sota(B(50),118); sota(B(51),124)
    for b in (94,95,96,97): sota(B(b),122); n('kellot@x',T(B(b)),.8,86,70); n('kellot@x',T(B(b))+.05,.8,91,60)        # jää murtuu
    for a,b in ((140,145),(148,152)):
        for k in range(a,b+1): sota(B(k),112); jyrina(B(k,.4),B(k+1),64,96)
    for b in (120,124,127): jyrina(B(b),B(b,1.4),60,100)
    for b in (4,8,12,16,20): n('kellot@x',T(B(b)),.8,84,34)
    sota(B(153),126); jatko(.5,b0=25,b1=39); jatko(.5,b0=42,b1=48); jatko(1.5,b0=89,b1=100); jatko(.5,b0=101,b1=119,osat=0); jatko(1.5,b0=120,b1=152); jatko(1.5,b0=153)
M['winter3']=dict(q=[(0,68),(150,42),(178.5,78)],rit=1.5,haent=5,dyn=[(1,.78),(21,.95),(25,.68),(40,.9),(45,1),(51,.85),(85,1),(101,.62),(120,1),(136,1.05),(140,1.12)],
 soit={**JOUSET,'solo':[('rebec',1,0),('luut',.4,0,'n')]},taso=T_(kellot__x=-42,traverso__v1=-35),lisa=talvi3,poik=[('v1',101,119,[('traverso',.9,0)])] ,
 laulu=[(9,'ka-mi-nar so-pral jat-tso','1.5*6 3',{'g':-6,'osat':'SAT'}),
  (36,'e a pas-so len-to e a pas-so len-to a pas-so','.5*15',{'g':-4}),(43.5,'per ti-mor di ka-der tser-se-nin-ten-ti','.5*9 1.5 1.5',{'g':-2}),
  (70.5,'ka-der a ter-ra','1.5 1.5 .5 1 1.5',{'g':1}),(126,'sin kil jat-tso','1.5*4'),(138,'si rom-pe si dis-ser-ra','1.5*7',{'g':1}),
  (150,'sen-ti-ru-sir dal-le fer-ra-te por-te','.5*9 1 .5',{'g':-4}),
  (208.5,'si-rok-ko bo-re-a e tut-ti i ven-ti in guer-ra','.75*4 .5 .25 .75 .75 .5 .25 .75 .5 .25 .75 1.5',{'g':1}),
  (220.5,'kue-stel ver-no ma tal ke tso-ja ap-por-te','.75*8 .5 .25 .75 1.5' ,{'g':2})])
TASO0['luut@solo']=-42
