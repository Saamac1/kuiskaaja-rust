# Kuoron osuudet: laula(isku, säkeet, kestot, g=dB, uni=stemma josta sävelet luetaan yksiäänisesti, yla=stemma josta sopraano ja muut soinnusta)
# Sanat: Dies irae -sekvenssi (Tuomas Celanolainen, 1200-luku), äännettynä suomalaisittain.
PUHE=[('luuranko',.3,2,'Kuolemantanssi.'),('vanha_luuranko',T(241),3,'Mors stupebit et natura.'),('luurankojattilainen',T(435),2,'Liber skriptus proferetur.'),('pikkuluuranko',T(1144.5),2,'Kvid sum miser tunk dikturus?')]
E1,E2='di-es i-re di-es il-la','sol-vet + se-klum in fa-vil + la'
K1,K2='2*7 1.8','2 1 1 1 1 1 1 2 2 3.6'
laula(8,E1,K1,-1,'tb1',osat='TB'); laula(24,E2,K2,-1,'tb1',osat='TB')
laula(100,E1,K1,2,'v1'); laula(116,E2,'2 1 1 1 1 1 1 2 2 2.8',2,'v1')
laula(132,'tes-te da-vit kum si-bil + la +','2 1 1 1.5 .5 2 2 2 2 1.8',0,'tb2',osat='TB')
laula(148,'kuan-tus tre-mor est fu-tu + rus +','2 1 1 1.5 .5 2 2 2 2 1.6',1,'tb2')
laula(164,'kuan-do ju-deks est ven-tu + rus +','2 1 1 1.5 .5 2 2 2 4 8',2,'v1')
laula(200,E1,K1,-7,yla='piano')                                                        # piano yksin
laula(336,'mors stu-pe-bit et na-tu-ra',K1,-3,'cb',osat='TB'); laula(352,'kum + re-sur-get kre-a-tu + ra',K2,-3,'cb',osat='TB')
laula(368,'ju-di-kan-ti res-pon-su-ra',K1,0,'cb'); laula(384,'li + ber skrip-tus pro-fe-re + tur','2 1 1 1 1 1 1 2 2 4',1,'cb')
def k(s): return [{'c':0,'c#':1,'d':2,'e':4,'f':5,'g':7,'ab':8,'a':9,'b':11}[x[:-1]]+12*(int(x[-1])+1) for x in s.split()]
# muunnelma IV: nelialkuinen kaanon, ääni kerrallaan pianon mukana
R1='re-kor-da-re je-su pi-e'
for t,v,s in ((518,'B','f3 e3 f3 d3 e3 c3 d3 e3'),(520,'T','c4 b3 c4 a3 b3 g3 a3 b3'),(524,'A','f4 e4 f4 d4 e4 c4 f4 e4'),(526,'S','c5 b4 c5 a4 b4 ab4 a4 a4')): laula(t,R1,'1*8' if v!='S' else '1*6 1 1',-4,osat=v,svl=k(s))
laula(534,'kuot sum kau-sa tu-e vi-e','2*7 2',-5,yla='piano'); laula(566,'ne me per-das il-la di-e','2*7 3',-6,yla='piano')
# muunnelma V: fuugan alut
for t,v in ((724,'A'),(740,'S'),(756,'T'),(772,'B')): laula(t,E1 if v in 'AT' else 'sol-vet se-klum in fa-vil-la','1*7 1.6',-1,'piano',osat=v)
laula(828,E1,'1*7 1.5',2,'vc'); laula(844,'sol-vet se-klum in fa-vil-la','1*7 1.5',2,'vc')
laula(956,E1,'2*6 2 2',1,yla='ob'); laula(982,'sol-vet se-klum in fa-vil-la','2*6 2 2',1,yla='ob')
laula(1121,'reks tre-men-de ma-jes-ta-tis','2 2 2 1 1 2 2 4',2,'fl')
# muunnelma VI
laula(1317,'sal-va me fons pi-e-ta-tis','1*7 2.5',0,yla='v1'); laula(1328,'kui sal-van-dos sal-vas gra-tis','1*7 2',0,yla='v1'); laula(1339,'reks tre-men-de ma-jes-ta-tis','1*7 2.5',0,yla='v1')
laula(1515,'kon-fu-ta-tis ma-le-dik-tis','1*7 2.5',2,yla='v1'); laula(1527,'flam-mis ak-ri-bus ad-dik-tis','1*7 2.5',2,yla='v1'); laula(1539,'vo-ka me kum be-ne-dik-tis a-men','1*9 1.5',2,yla='v1')
# loppu: pasuunat ja miehet, käyrätorvet ja naiset kaanonissa iskua myöhemmin
laula(1692,E1,'2*6 1 2.8',2,'tuba',osat='TB'); laula(1708,E2,'2 1 1 1 1 1 1 2 2 3.5',2,'tuba',osat='TB')
laula(1693,E1,'2*5 1 1 2.8',2,'cor',osat='SA'); laula(1709,'sol-vet se-klum in fa-vil + la','2 1 1 1 1 2 2 2 2.6',2,'cor',osat='SA')
laula(1756,'do-na e-is re-kui-em','2*6 3.6',2,svl={'S':[69]*7,'A':[62]*7,'T':[57]*7,'B':[50]*7})
laula(1772,'a','7.4',2,svl={'S':[74],'A':[62],'T':[62],'B':[50]}); laula(1780,'men','1.5',3,svl={'S':[74],'A':[62],'T':[62],'B':[50]})
# loppunousun glissandot: partituurissa vain oktaavit ja sana glissando, reitti on oma
YLA=[(1660.05,105),(1664.06,93),(1668.06,105),(1672.06,93),(1676.06,105),(1680.07,105),(1684.07,105),(1688.07,105),(1692.07,105)]
for i,((a,p),(b,q)) in enumerate(zip(YLA,YLA[1:])): c=(a+b)/2; gliss(a,c,p,45,84+i*3,62+i*3); gliss(c,b,45,q,62+i*3,90+i*3)
