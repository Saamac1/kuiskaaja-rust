# Chiptune-version asetukset (korvaa osat.py:n, sama muoto). Tahti osuu ruutuihin: kuudestoistaosa on tasan RUUDUT ruutua 50 Hz:n ruututilassa, 4 = 187,5 iskua minuutissa.
RUUDUT=float(sys.argv[3]) if len(sys.argv)>3 else 4
def B(b,i=0): return 2*(b-1)+i
TEMPO=[(0,750/RUUDUT),(196,750/(RUUDUT+1))]
for k,g,m,d,pa in (('arp',91,-31,-27,72),('sid',39,-23.1,-25,60),('pulssi',1,-28.4,-35.5,44),('clavi',8,-36.4,-37,84),('vaski',57,-28,-29,80),('kvintti',63,-28,-31,46),('rasia',11,-39.5,-38,40),
 ('surina',85,-28,-30,64),('kantti',81,-27.4,-32,64),('saha',82,-28,-30,64),('ohut',69,-28,-32,64),('kolmio',73,-28,-31,64)): NUM[k]=g; MIT[g]=m; TASO[k]=(d,pa)
LY=dict(sarja=(84,64)); NAPP=()
KO='arp'; BA='arp:s sid:l'                                   # soinnut 50 Hz:n arpeggiona yhdellä kanavalla, basso erikseen
SOIT=[(0,'surina kantti',KO,BA),(B(5),'ohut',KO,BA),(B(7),'kantti ohut:.6',KO,BA),(B(15),'ohut kolmio',KO,BA),
 (B(23),'kantti saha:.6','pulssi clavi','pulssi sid:l'),(B(31),'surina kantti:.8','pulssi:.65 clavi','pulssi:.65 sid:l:.8'),(B(39),'saha ohut:.7',KO,BA),(B(43),'kantti ohut',KO,BA),
 (B(45),'ohut kolmio:.8',KO,'vaski sid:l'),(B(50),'kantti ohut',KO,BA),(B(51),'surina','vaski kvintti:.8',BA),
 (B(59),'kantti ohut',KO+' rasia:.8',BA),(B(67),'saha surina',KO+':.8 rasia:.6',BA),
 (B(75),'surina kantti',KO+' vaski:y','arp:s sid:l kvintti:l'),(B(79),'saha kantti','vaski kvintti:.8',BA),
 (B(87),'surina kantti',KO,BA),(B(91),'ohut','pulssi clavi','pulssi sid:l'),(B(95),'kantti kolmio',KO+' rasia',BA),(B(99),'kantti ohut:.6',KO,BA)]
DY=[(0,1.05),(2,1.05,'r'),(8,.65),(12,.6),(28,.68,'r'),(44,.65),(44.1,.65,'r'),(46,.9),(46.1,.9,'r'),(48,.65),(48.1,.65,'r'),(50,.92),(50.1,.92,'r'),(56,.65,'r'),(58,.88,'r'),(60,.7),(60.1,.7,'r'),(62,.92),(62.1,.92,'r'),(64,.7),(64.1,.7,'r'),(66,.95),(66.1,.95,'r'),
 (72,.65,'r'),(74,.9,'r'),(76,.72),(84,.8,'r'),(88,.75),(100,.9),(108,.8,'r'),(116,.95),(132,1.,'r'),(148,1.15),(172,1.1),(176,.95,'r'),(188,.6,'r'),(196,.7),(204,.65)]
# ==== LYOMAT
K_,SN,HA,AV=36,38,42,46                                       # basari, virveli, haitsu, avohaitsu
def isku(t,p,v): lyo('sarja',T(t),p,v,.08)
for b in range(7,103):
    g=dyn(B(b)); t=B(b)
    if b<23 or 39<=b<45:
        for x in (.5,1.5): isku(t+x,HA,62*g)
        if b>=15: isku(t,K_,84*g)
    elif b<39:                                                # leijunta: tahti hiljaa, tahti virvelin nousua
        if b in (24,26,28,32,34,36):
            for k in range(8): isku(t+k*.25,SN,34+6*k)
        else: isku(t,K_,96*g)
    elif b<50:
        isku(t,K_,96*g); isku(t+1,SN,74*g)
        for x in (.5,1.5): isku(t+x,HA,60*g)
    elif b<57:
        isku(t,K_,104*g); isku(t+1,K_,90*g)
        for x in (.5,1.5): isku(t+x,SN,78*g)
    elif b<59:
        for k in range(8): isku(t+k*.25,SN,44+4*(k+8*(b-57)))
    elif b<87:                                                # laukka
        isku(t,K_,108*g); isku(t+1,K_,98*g)
        for x in (.5,1.5): isku(t+x,SN,88*g)
        for k in range(8): isku(t+k*.25,HA,(56 if k%2==0 else 40)*g)
        if b in (66,74,78,82,86):
            for x in (1.25,1.75): isku(t+x,SN,80*g)
    elif b<91: isku(t,K_,96*g); isku(t+1,SN,76*g)
    elif b<99:
        for x in (.5,1.5): isku(t+x,HA,58*g)
for t in (0,B(3)): isku(t,K_,110); isku(t,AV,80)
for t in (B(59),B(67),B(75)): isku(t,AV,96)
isku(B(99),K_,90); isku(B(101),K_,84)
