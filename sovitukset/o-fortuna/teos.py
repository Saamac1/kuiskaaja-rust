# O Fortuna (Codex Buranus, 1200-luku), oma sävellys luurankokuorolle. D-molli, 6/8.
import struct, random
random.seed(13); Q=480; E=240; SEC=.215           # kahdeksasosa sekunteina
def vlq(n):
    o=[n&127]; n>>=7
    while n: o.append(n&127|128); n>>=7
    return bytes(reversed(o))
def trk(ev):
    ev.sort(key=lambda e:(e[0],e[1][0]&0xF0==0x90)); o=b''; l=0
    for t,b in ev: o+=vlq(t-l)+b; l=t
    return b'MTrk'+struct.pack('>I',len(o)+4)+o+b'\0\xff\x2f\0'
PARTS={'luut':(14,112,84),'laatat':(13,84,44),'rebec':(41,96,76),'liira':(22,52,54),'sotarumpu':(117,112,64),'keha':(118,96,52),'alasin':(115,60,92),
 'kello':(15,84,64),'blockwerk':(20,60,64),'serpentti':(59,84,58),'sackbut':(58,72,72),'teorbi':(33,100,64),'psalttari':(46,84,36),'regaali':(19,50,70)}
ev={}; ch={}
for i,(n,(p,v,pan)) in enumerate(PARTS.items()):
    c=i if i<9 else i+1; ch[n]=c; ev[n]=[(0,bytes((0xC0|c,p-1))),(0,bytes((0xB0|c,7,v))),(0,bytes((0xB0|c,10,pan)))]
def N(w,t,d,n,v):
    a=max(0,int(t*E)+random.randint(-4,4)); v=max(1,min(127,int(v)+random.randint(-4,4))); c=ch[w]
    ev[w]+=[(a,bytes((0x90|c,n,v))),(a+max(30,int(d*E)),bytes((0x80|c,n,0)))]
R4=[2,1,2,1]; R7=[2,1,2,1,2,1,3]
MEL=[[62,69,68,69],[65,69,68,65],[62,64,65,63,62,61,62], [70,69,67,65],[67,65,64,62],[65,67,69,70,69,68,69],
     [74,73,74,69],[72,71,72,67],[70,69,70,65,64,65,64], [69,68,69,65],[67,66,67,63],[65,64,63,61,62,61,62]]
HAR='Dm Dm Dm Dm Gm C F A Dm C Bb A Dm Eb A Dm'.split()
CH={'Dm':(38,(2,5,9)),'Gm':(43,(7,10,2)),'C':(36,(0,4,7)),'F':(41,(5,9,0)),'A':(45,(9,1,4)),'Bb':(46,(10,2,5)),'Eb':(39,(3,7,10))}
TXT=[[" o| for tu na"," ve lut| lu na"," sta tu| va ri a bi lis"," sem per| kres kis"," aut| de kres kis"," vi ta| de tes ta bi lis",
 " nunk| ob du rat"," et| tunk| ku rat"," lu do| men tis| a tsi em"," e ges ta tem"," po tes ta tem"," dis sol vit| ut| gla tsi em"],
 [" sors| im ma nis"," et| i na nis"," ro ta| tu| vo lu bi lis"," sta tus| ma lus"," va na| sa lus"," sem per| dis so lu bi lis",
 " o bum bra ta"," et| ve la ta"," mi hi| kvo kve| ni te ris"," nunk| per| lu dum"," dor sum| nu dum"," fe ro| tu i| ske le ris"],
 [" sors| sa lu tis"," et| vir tu tis"," mi hi| nunk| kon tra ri a"," est| af fek tus"," et| de fek tus"," sem per| in| an ga ri a",
 " hak| in| ho ra"," si ne| mo ra"," kor de| pul sum| tan gi te"," kvod| per| sor tem"," ster nit| for tem"," me kum| om nes| plan gi te"]]
def syl(s): return [(' ' if i==0 else '')+x for w in s.split('|') for i,x in enumerate(w.split())]
BAR0=[0,1,2,4,5,6,8,9,10,12,13,14]
def tones(c,tr): return CH[c][0]+tr,[(p+tr)%12 for p in CH[c][1]]
def under(n,pcs,k):                       # k:s sointusävel vähintään terssin verran alempana
    m=n-3
    while True:
        if m%12 in pcs:
            k-=1
            if k==0: return m
        m-=1
P={}                                      # laulaja -> säkeet
def sing(who,t0,st,i,tr=0,voice='mel',gain=0,stretch=1,key=0):
    m=MEL[i]; r=R4 if len(m)==4 else R7; s=syl(TXT[st][i]); assert len(s)==len(m),(s)
    a=0; o=[]
    for n,d,x in zip(m,r,s):
        c=HAR[BAR0[i]+int(a//6)]; b,pcs=tones(c,key); h=n+key
        if voice=='h2': h=under(h,pcs,1)
        if voice=='h3': h=under(h,pcs,2)
        if voice=='bas': h=b if (a%6)<3 else (b+7 if b<43 else b-5)
        o.append((x,h+tr,d*stretch)); a+=d
    P.setdefault(who,[]).append((t0+BAR0[i]*6,gain,o)); 
BASSOT=['basso1','basso2','jattilainen']; KUISK=['vahti','vanha','noita','pikku','kuiskaaja']
def bones(t,c,v,key=0):                   # luukapulat: murtosointu takapotkuin
    _,p=tones(c,key); s=[60+((x-0)%12) for x in p]; s=sorted(s)
    for o,k,d in ((0,0,0),(1,2,-22),(2,1,-12),(3,2,-4),(4,1,-22),(5,0,-12)): N('luut',t+o,.5,s[k]+12,v+d)
def groove(t,c,lv,key=0):
    b,p=tones(c,key)
    N('teorbi',t,2.6,b,98); N('teorbi',t+3,1.8,b+7 if b<43 else b-5,82); N('teorbi',t+5,.9,b,70)
    N('sotarumpu',t,1,38,100 if lv else 80); 
    for o,v in ((2,54),(3,78),(5,60)): N('keha',t+o,.5,50 if o==3 else 57,v)
    if lv>=1: N('laatat',t+1,.5,60+p[1]%12,66); N('laatat',t+2,.5,60+p[2]%12,72); N('laatat',t+4,.5,60+p[1]%12,66); N('laatat',t+5,.5,60+p[2]%12,72)
    if lv>=2:
        N('serpentti',t,5.6,b,90); N('sotarumpu',t+3,1,43,84); N('sotarumpu',t+5,.6,43,66)
        for x in p: N('blockwerk',t,5.8,48+x%12,70)
    if lv>=3: N('alasin',t+3,1,74,72)
# --- alku: keskiyön kello, luut kolisevat, kuiskaus
t=0
for k in range(4): N('kello',t+k*12,14,50,104-k*4)
for k in range(5,24):
    if random.random()<.55: N('luut',t+k*1.5+random.random(),.4,random.choice((62,65,68,69,74,80)),46+k*2)
for b in range(4,8):
    N('liira',t+b*6,5.9,38,60); N('liira',t+b*6,5.9,45,54); N('keha',t+b*6,.5,45,70+b*3); N('keha',t+b*6+3,.5,50,60+b*3); bones(t+b*6,'Dm',56+b*4)
for k,w in enumerate(KUISK[:4]): P.setdefault(w,[]).append((t+13+k*.35,2,[(' o',50,2),(' for',50,1),('tu',50,2),('na',50,3)])); P[w].append((t+37+k*.3,3,[(' o',50,2),(' for',50,1),('tu',50,2),('na',50,2)]))
t+=48
# --- 1. säkeistö: matala yksiääninen kuoro ja kuiskaava varjo
for b,c in enumerate(HAR): groove(t+b*6,c,0 if b<8 else 1); bones(t+b*6,c,70 if b<8 else 82); N('liira',t+b*6,5.95,38,56); N('liira',t+b*6,5.95,45,50)
for i in range(12):
    for w in BASSOT[:2]+['tenori1']: sing(w,t,0,i,-12)
    if i%3==2:
        for w in KUISK: sing(w,t,0,i,-12,gain=0)
t+=96
def danssi(t,key=0,lv=1):                 # välisoitto: rebec ja luut
    H='Dm Eb Dm A Gm Dm Eb A'.split()
    F=[(74,1),(69,1),(74,1),(77,2),(74,1),(75,1),(70,1),(75,1),(79,2),(75,1),(77,1),(76,1),(74,1),(73,1),(74,1),(69,1),(73,3),(69,2),(70,1),
       (74,1),(70,1),(67,1),(70,2),(74,1),(77,1),(74,1),(69,1),(74,2),(77,1),(79,1),(75,1),(70,1),(67,2),(70,1),(69,1),(73,1),(76,1),(81,3)]
    assert sum(d for _,d in F)==48,sum(d for _,d in F)
    a=t
    for n,d in F: N('rebec',a,d*.85,n+key,98); N('luut',a,.5,n+key,92); a+=d
    for b,c in enumerate(H): groove(t+b*6,c,lv,key); N('liira',t+b*6,5.9,45+key,54); [N('psalttari',t+b*6+o,1.5,60+x%12,74) for o,x in zip((1,2,4),tones(c,key)[1])]
danssi(t); t+=48
# --- 2. säkeistö: noita ja pikkuluuranko vastaan matala kuoro, kaanonkuiskaus
for b,c in enumerate(HAR):
    hi=(b//4)%2==0; groove(t+b*6,c,1 if hi else 2)
    if hi:
        for o,x in zip((0,1,2,3,4,5),tones(c,0)[1]*2): N('psalttari',t+b*6+o,2,60+x%12+(12 if o>2 else 0),80)
    else: bones(t+b*6,c,88)
for i in range(12):
    if (i//3)%2==0:
        for w in ('sopraano1','sopraano2'): sing(w,t,1,i,0)
        sing('altto',t,1,i,0,'h2',-2)
        for w in ('vahti','vanha'): sing(w,t+3,1,i,-12,gain=-1) if i%3<2 else None
    else:
        for w in BASSOT+['tenori1']: sing(w,t,1,i,-12)
        sing('tenori2',t,1,i,-12,'h2',-1)
t+=96
danssi(t,0,2)
for n in (0,24): N('kello',t+n,14,50,96)
t+=42                                      # viimeisen tahdin tilalle rumputäyte ja nousu e-molliin
for k in range(6): N('sotarumpu',t+k,.6,38+k,84+k*7); N('alasin',t+k,.4,74,50+k*8)
t+=6
# --- 3. säkeistö: koko kuoro, neljä ääntä, sävelaskelta ylempänä
KEY=2
for b,c in enumerate(HAR[:14]):
    groove(t+b*6,c,3,KEY); bones(t+b*6,c,100,KEY)
    for x in tones(c,KEY)[1]: N('regaali',t+b*6,5.8,60+x%12,74)
    if b%4==0: N('kello',t+b*6,20,52,104)
def full(i,t,st=1,g=0):
    for w in ('sopraano1','sopraano2'): sing(w,t,2,i,0,'mel',g,st,KEY)
    sing('altto',t,2,i,0,'h2',g-1,st,KEY)
    for w in ('tenori1','tenori2'): sing(w,t,2,i,-12,'mel',g,st,KEY)
    sing('basso1',t,2,i,-12,'h3',g,st,KEY); sing('basso2',t,2,i,0,'bas',g,st,KEY); sing('jattilainen',t,2,i,0,'bas',g,st,KEY)
    for w in KUISK: sing(w,t,2,i,-12,'mel',g-1,st,KEY)
for i in range(11): full(i,t)
a=t; m=MEL
for n,d in [(n,d) for i in range(11) for n,d in zip(MEL[i],R4 if len(MEL[i])==4 else R7)]:
    N('sackbut',a,d*.9,n+KEY-12,88); N('rebec',a,d*.9,n+KEY,84); a+=d
full(11,t,2)                                # "mecum omnes plangite" kaksinkertaisin kestoin
t+=84
for b,(c,l) in enumerate((('A',12),('Dm',12))):
    bb,p=tones(c,KEY)
    for x in p: N('blockwerk',t,l,48+x%12,84); N('regaali',t,l,60+x%12,80)
    N('serpentti',t,l,bb,100); N('teorbi',t,l,bb,110); N('kello',t,24,52,112); N('alasin',t,1,74,90)
    for k in range(0,l,2): N('sotarumpu',t+k,1,40,100 if k%6==0 else 72)
    a=t
    for n,d in list(zip(MEL[11],R7))[0 if b==0 else 4:4 if b==0 else 7]: N('sackbut',a,d*1.9,n+KEY-12,96); N('luut',a,.5,n+KEY+12,104); N('luut',a+d,.5,n+KEY,88); a+=d*2
    t+=l
# --- loppu: luut romahtavat, nauru, viimeinen kello
for k in range(26): N('luut',t+k*.33+random.random()*.2,.3,max(50,92-k*2+random.randint(-3,3)),108-k*2.6)
N('sotarumpu',t,2,38,118); N('kello',t+10,24,40,110); END=t+34; N('luut',t+26,.4,62,60); N('luut',t+26.7,.4,57,44)
SPEECH=[('nauraja1',t+7,0,'[nauru]'),('nauraja2',t+9.5,-3,'[nauru]'),('kuiskaaja',t+17,4,'O Fortuna.')]
# nimi: pohjaääni, väylä, henkäys, nopeus, dB, panorointi, sentit, ms
V={'basso1':('luuranko',1.0,.8,1.5,0,-.2,0,0),'basso2':('luuranko',.94,1,1.5,-1,.25,-5,8),'jattilainen':('luuranko',.86,1,1.5,-1,0,4,12),
 'tenori1':('luuranko',1.1,.8,1.5,0,.35,5,5),'tenori2':('luuranko',1.16,1,1.5,-1,-.4,-7,14),
 'sopraano1':('luuranko',1.32,.6,1.5,0,-.15,0,0),'sopraano2':('luuranko',1.42,.8,1.5,-2,.2,8,12),'altto':('luuranko',1.24,.8,1.5,-2,.5,-4,7),
 'vahti':('luurankovahti',1,1,1.9,-6,-.7,0,10),'vanha':('vanha_luuranko',1,1,2.4,-7,.7,0,25),'noita':('luurankonoita',1,1,2.1,-7,-.5,0,30),'pikku':('pikkuluuranko',1,1,1.6,-8,.55,0,0),
 'kuiskaaja':('kuiskaava_luuranko',1,1,2,-6,0,0,18),'nauraja1':('luuranko',.95,1,1,-2,-.4,0,0),'nauraja2':('luuranko',1.3,1,1,-4,.45,0,0)}
f=open('kuoro.txt','w')
for n,v in V.items():
    f.write('V\t'+'\t'.join(map(str,v))+'\n')
    for t0,g,o in P.get(n,[]): f.write('P\t%f\t%s\t'%(t0*SEC,g)+'\t'.join('%s;%s;%f'%(x,h,d*SEC) for x,h,d in o)+'\n')
    for w,t0,g,x in SPEECH:
        if w==n: f.write('S\t%f\t%s\t%s\n'%(t0*SEC,g,x))
ev['kello'].append((int(END*E),bytes((0xB0|ch['kello'],7,0))))
open('luut.mid','wb').write(b'MThd'+struct.pack('>IHHH',6,1,len(ev)+1,Q)+trk([(0,b'\xff\x51\x03'+struct.pack('>I',int(SEC*2e6))[1:])])+b''.join(trk(e) for e in ev.values()))
r=[h for v in P.values() for p in v for _,h,_ in p[2]]; print('laulualue',min(r),max(r),'kesto %.1f s'%(END*SEC))
