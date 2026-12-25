# Asetukset. Iskut neljäsosina (tahti b alkaa iskusta 2(b-1)). SOIT = (isku, kimalainen, oikea käsi, vasen käsi); valinnat ks. sovitus.py.
TEMPO=[(0,166),(196,150)]
def B(b,i=0): return 2*(b-1)+i
JA='psalttari harppu:.8'; BA='gamba:.7 teorbi'
SOIT=[(0,'krumm rebec traverso:.8',JA+' luut','gamba teorbi'),(B(5),'krumm fiideli',JA,BA),(B(7),'krumm rebec:.7',JA,BA),(B(15),'krumm traverso',JA+' lasi:.6',BA),
 (B(23),'krumm fiideli','gamba:.9 luut:.6',BA+' luut:.6'),(B(31),'krumm rebec','fiideli:.9 luut:.6',BA+' luut:.6'),(B(39),'krumm skalmeija',JA,BA),(B(43),'krumm rebec',JA,BA),
 (B(45),'krumm rebec:.8',JA+' positiivi:.6','sackbut:1.35 dulcimer:1.3'),(B(50),'krumm rebec',JA,BA),(B(51),'krumm gamba','skalmeija:1.2 busine luut','teorbi'),
 (B(59),'krumm rebec',JA+' positiivi:.8','bassogamba sackbut teorbi'),(B(67),'krumm rebec traverso',JA+' positiivi:.8','bassogamba sackbut teorbi'),
 (B(75),'krumm skalmeija rebec','busine positiivi dulcimer','sackbut bassogamba teorbi'),(B(79),'krumm rebec','busine dulcimer','sackbut:.8 teorbi'),
 (B(87),'krumm rebec traverso',JA+' positiivi:.7','bassogamba teorbi'),(B(91),'krumm fiideli',JA+' gamba:.6 luut:.5',BA+' luut:.5'),(B(95),'krumm rebec',JA+' lasi:.7',BA),(B(99),'krumm rebec',JA+' positiivi','gamba teorbi')]
DY=[(0,1.05),(2,1.05,'r'),(8,.6),(12,.55),(28,.62,'r'),(44,.62),(44.1,.6,'r'),(46,.85),(46.1,.85,'r'),(48,.62),(48.1,.6,'r'),(50,.88),(50.1,.88,'r'),(56,.6,'r'),(58,.85,'r'),(60,.65),(60.1,.65,'r'),(62,.9),(62.1,.9,'r'),(64,.65),(64.1,.65,'r'),(66,.92),(66.1,.92,'r'),
 (72,.62,'r'),(74,.88,'r'),(76,.65),(84,.75,'r'),(88,.7),(100,.85),(108,.75,'r'),(116,.92),(132,.95,'r'),(144,.95,'r'),(148,1.12),(172,1.08),(176,.9,'r'),(188,.55,'r'),(196,.62),(200,.6),(204,.6)]
# ==== LYOMAT
for b in (7,9,15,17,39): pam(B(b),.5)
for b in list(range(59,75))+[79,80,81,82,83,84,85,86,87,88]: pam(B(b),.6)
for b in (75,76,77,78): pam(B(b),.95); lyo('nahka',T(B(b,.5)),45,85); lyo('nahka',T(B(b,1)),50,75)
for b in range(59,87):
    lyo('nahka',T(B(b,1)),50,46 if b<75 else 60)
    if b>=67: lyo('nahka',T(B(b,1.5)),50,34)
for b in (24,26,32,34): jyrina(B(b),B(b,1.9),30,64,43)
jyrina(B(55),B(59),24,100,38); jyrina(B(73),B(75),30,96,38); pam(0,.95); pam(B(3),.7)
pam(B(101),.7)
