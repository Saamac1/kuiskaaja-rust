# Asetukset. Iskut neljäsosina alusta (tahti b alkaa iskusta 4(b-1)). SOIT = (isku, oikea käsi, vasen käsi, jalkio); valinnat ks. sovitus.py.
PUHE=[('luuranko',.35,2,'Tokkaata ja fuuga.')]
TEMPO=[(0,40),(7,42),(12,86),(38,42),(44,74),(60,58),(84,82),(106,44),(116,46),(118,80),(504,44),(506,56),(516,42),(524,40),(530,60),(546,74),(558,56),(560,40),(566,34)]
JALKA='bassogamba sackbut teorbi'
SOIT=[(0,'blockwerk rebec luut','blockwerk sackbut luut',JALKA),(12,'rebec psalttari','gamba dulcimer',JALKA),(38,'blockwerk busine:.8','blockwerk sackbut:.8',JALKA),
 (40.9,'rebec luut','gamba',JALKA),(44,'rebec dulcimer psalttari','luut fiideli:.6',JALKA),(60,'skalmeija psalttari luut:.8','fiideli dulcimer:.7',JALKA),(84,'psalttari luut lasi:.7','harppu dulcimer:.7 gamba:.5',JALKA),
 (106,'blockwerk busine rebec:.7','blockwerk sackbut',JALKA),(118,'rebec psalttari','skalmeija harppu','bassogamba teorbi'),(156,'rebec psalttari','fiideli harppu','bassogamba teorbi'),(204,'rebec psalttari','fiideli dulcimer:.6',JALKA),
 (228,'skalmeija harppu','gamba dulcimer:.6','bassogamba teorbi'),(244,'rebec luut positiivi:.8','gamba','bassogamba'),(248,'traverso psalttari','gamba','bassogamba'),(252,'rebec luut positiivi:.8','gamba','bassogamba'),(256,'traverso psalttari','gamba','bassogamba'),
 (260,'rebec luut','gamba','bassogamba'),(278,'rebec psalttari','skalmeija harppu','bassogamba teorbi'),(292,'harppu dulcimer:.8 lasi:.6','harppu dulcimer:.8 gamba:.5','bassogamba teorbi'),(332,'rebec psalttari','gamba dulcimer:.7','bassogamba teorbi'),
 (342,'skalmeija fiideli','harppu gamba',JALKA),(369,'rebec psalttari','fiideli dulcimer:.7','bassogamba teorbi'),(418,'rebec psalttari','skalmeija dulcimer:.7',JALKA),(456,'lasi harppu:1.2','harppu:1.2 dulcimer:.7','bassogamba teorbi'),
 (476,'rebec psalttari busine:.55','sackbut:.7 dulcimer:.8',JALKA),(504,'blockwerk busine','blockwerk sackbut',JALKA),(506,'rebec psalttari dulcimer:.6','gamba psalttari',JALKA),(516,'blockwerk busine','blockwerk sackbut',JALKA),(530,'rebec psalttari luut','gamba dulcimer:.8',JALKA),
 (546,'busine blockwerk luut','sackbut blockwerk',JALKA),(560,'blockwerk busine rebec','blockwerk sackbut gamba',JALKA)]
DY=[(0,1.),(7,.7,'r'),(8.9,1.),(12,.6,'r'),(24,.9),(28,.95,'r'),(38,.75),(38.1,.75,'r'),(40.9,1.),(44,.7,'r'),(52,.95,'r'),(60,.9),(76,1.),(84,1.,'r'),(100,.6,'r'),(106,1.05),(118,.72),(136,.74,'r'),(156,.85),(204,.95),(222,.8),
 (244,.95),(248,.55),(252,.95),(256,.55),(260,.8,'r'),(278,.9),(292,.62),(332,.7,'r'),(342,.92),(369,.8),(418,.95),(456,.55,'r'),(476,1.),(504,1.05),(506,.85),(516,1.),(530,.7,'r'),(546,1.08),(560,1.1),(572,1.1)]
# ==== KUORO JA LYOMAT
KY='ky-ri-e e-le-i-son e-le-i-son'
def teema(t,sav,osat,g):                                     # fuugan teeman kahdeksasosat
    laula(t,KY,'.5*10 1.4',g,osat=osat,svl=savelet(sav))
D_,G_,F_,C_='f4 e4 d4 c#4 d4 e4 f4 a3 b3 c#4 d4','bb4 a4 g4 f#4 g4 a4 bb4 d4 e4 f#4 g4','a4 g4 f4 e4 f4 g4 a4 c4 d4 e4 f4','eb4 d4 c4 b3 c4 d4 eb4 g3 a3 b3 c4'
teema(119,D_,'T',-1); teema(127,G_,'A',-1); teema(155,D_,'S',0); teema(205,G_,'TB',1); teema(227,F_,'A',-1); teema(279,D_,'SA',0); teema(343,C_,'TB',1); teema(351,C_,'A',-1)
teema(369,G_,'S',0); teema(419,D_,'SA',1); teema(435,D_,'TB',2); teema(493,D_,'SATB',2)
laula(7,'a men','1.9 1.2',1); laula(38,'a','2.9',0); laula(106,'ky-ri-e-lei-son','1 1 2 1.9 1.9',1)
laula(136,'o kris-te e-le-i-son','2*6 3.4',-3); laula(294,'o kris-te e-le-i-son','2*6 3.4',-5); laula(312,'o kris-te e-le-i-son','2*6 3.4',-4); laula(456,'o kris-te e-le-i-son','4*3 2 2 2 1.8',-3)
laula(504,'a','1.9',2); laula(516,'mi-se-re','3 1 1.9',1); laula(525.5,'no-bis','.5 3.8',1)
laula(560,'ky-ri-e e-le-i-son','2 1 1 2 1 1 3.9',3)
for a,b,x,y in ((6,9,30,80),(38,41,30,70),(90,92,40,90),(502,504,40,100),(518,520,50,90),(568,571.6,112,60)): jyrina(a,b,x,y,38)
for t in (9,44,106,107,108,110,112,114,116,504,516,519,520,546,548,550,552,554,556,558,560,564,568): pam(t,.9)
for t in (205,206,208,210,212,343,344,346,348,435,436,438,440,493,494,496,498): pam(t,.7)
for t in range(456,476,2): lyo('nakkarat',T(t),38,60+t-456,.4)
for t in (546,546.75,547,547.5): 
    for k in range(4 if t!=547.5 else 3): lyo('nakkarat',T(t+k*4),38+(k%2)*5,88)
lyo('kello',.05,38,46,4); lyo('kello',T(7),38,56,5); lyo('kello',T(504),46,60,5); lyo('kello',T(568),38,72,7)
