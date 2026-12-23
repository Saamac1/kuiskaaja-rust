# Gaudete (Piae Cantiones 1582), oma sovitus. Kertosäe: alkuperäiset neljä ääntä g-mollista a-molliin.
# Säkeistö: perinteinen sävelmä (Praetorius 1609). Aikayksikkö: kahdeksasosa.
import struct, random
random.seed(4); Q=480; E8=Q//2
def vlq(n):
    o=[n&127]; n>>=7
    while n: o.append(n&127|128); n>>=7
    return bytes(reversed(o))
def trk(ev):
    ev.sort(key=lambda e:(e[0],e[1][0]&0xF0==0x90)); o=b''; l=0
    for t,b in ev: o+=vlq(t-l)+b; l=t
    o+=b'\0\xff\x2f\0'; return b'MTrk'+struct.pack('>I',len(o))+o
PARTS={'sopraano':(55,34,50),'altto':(55,28,86),'tenori':(53,34,74),'basso':(53,34,56),'sinkki':(60,58,90),'skalmeija':(69,58,38),
 'sackbut':(58,70,64),'urut':(18,52,64),'luuttu':(25,72,44),'rebec':(41,120,78),'harppu':(47,122,40),'rumpu':(118,116,60),'kello':(15,58,64),'tiuut':(113,48,92),'teorbi':(33,92,64)}
ev={}; ch={}
for i,(n,(p,v,pan)) in enumerate(PARTS.items()):
    c=i if i<9 else i+1; ch[n]=c
    ev[n]=[(0,bytes((0xC0|c,p-1))),(0,bytes((0xB0|c,7,v))),(0,bytes((0xB0|c,10,pan)))]
def N(w,t,d,n,v):
    a=max(0,int(t*E8)+random.randint(-5,5)); v=max(1,min(127,v+random.randint(-5,5))); c=ch[w]
    ev[w]+=[(a,bytes((0x90|c,n,v))),(a+max(30,int(d*E8)),bytes((0x80|c,n,0)))]


DUR=[4,4,4,2,2,4,2,4,2,4,4,4,4,6,2,4,2,4,2,4,8]; assert sum(DUR)==76
SA=[69,69,67,69,71,72,72,71,69,67,67,67,69,71,69,67,69,71,69,67,69]
AL=[64,64,64,64,67,67,67,67,64,64,64,64,64,67,64,64,62,67,62,64,64]
TE=[57,60,59,60,62,64,64,62,60,59,59,59,60,62,60,59,57,55,57,59,57]
BA=[57,57,52,57,55,48,48,55,57,52,52,52,57,55,57,52,54,55,54,52,45]
V=[(69,2),(69,2),(67,2),(69,2),(72,2),(71,2),(69,4),(69,2),(65,2),(64,2),(65,2),(62,4),(62,4),
   (62,2),(62,2),(65,2),(62,2),(65,2),(67,2),(69,4),(72,2),(69,2),(71,2),(72,2),(69,4),(69,4)]
assert sum(d for _,d in V)==64
CH={'Am':(45,(52,57,60,64)),'Dm':(38,(50,57,62,65)),'F':(41,(53,57,60,65)),'G':(43,(50,55,59,62))}
VC='Am Am Am Am Dm Dm Dm Dm Dm Dm Dm F Am G Am Am'.split()      # neljän kahdeksasosan välein
def line(w,t,ns,v,tr=0,leg=.95):
    for n,d in zip(ns,DUR): N(w,t,d*leg,n+tr,v+(8 if d>=4 else 0)); t+=d
def solo(w,t,v,tr=0,leg=.95):
    for n,d in V: N(w,t,d*leg,n+tr,v+(6 if d>=4 else 0)); t+=d
def refr(t,lv):
    line('sopraano',t,SA,92); line('altto',t,AL,82); line('tenori',t,TE,96); line('basso',t,BA,92)
    line('urut',t,SA,74); line('urut',t,BA,74); line('urut',t,TE,66)
    if lv>=1:
        line('sackbut',t,BA,88); line('sinkki',t,TE,90,12)
        a=0
        for d in DUR:                                    # rumpu seuraa sanojen rytmiä
            N('rumpu',t+a,.6,45 if d>=4 else 52,104 if d>=4 else 84)
            if d>=4: N('rumpu',t+a+2,.4,57,58); N('rumpu',t+a+3,.4,57,44)
            a+=d
    if lv>=2: line('skalmeija',t,SA,88); line('teorbi',t,BA,90)
    if lv>=2:
        for x in range(0,72,4): N('tiuut',t+x,1,93,70 if x%8 else 90)
    if lv>=3:
        line('rebec',t,AL,84); line('harppu',t,SA,96,12)
        for x in (0,8,24,48,68): N('kello',t+x,8,57,96)
    return t+76
def pluck(w,t,v,up=0,bass=0):
    for i,c in enumerate(VC):
        b,a=CH[c]; T=t+i*4
        for q,ks in enumerate(((0,2),(3,),(1,),(2,))):
            for k in ks: N(w,T+q,2.2,a[k]+up,v-(14 if q else 0))
        if bass: N('teorbi',T,3.8,b,bass)
def drum(t,v):
    for x in range(0,64,8):
        for o,n,d in ((0,45,0),(3,57,-34),(4,50,-14),(6,57,-24),(7,57,-36)): N('rumpu',t+x+o,.5,n,v+d)
def drone(w,t,ns,v):
    for n in ns: N(w,t,16,n,v); N(w,t+16,28,n if n!=52 else 50,v) ; N(w,t+44,20,n,v)
t=2
for x in (0,): N('kello',t-2,8,57,92)
t+=6; t=refr(t,0)
solo('tenori',t,104,-12); drone('urut',t,(45,52),58); t+=64                       # munkki yksin ja borduna
t=refr(t,1)
solo('rebec',t,96); pluck('luuttu',t,88,0,90); drum(t,84); t+=64                  # rebec ja luuttu
t=refr(t,2)
solo('sopraano',t,102); pluck('harppu',t,84,12); drone('urut',t,(57,),46); t+=64  # nunna ja harppu
t=refr(t,2)
solo('sopraano',t,98); solo('tenori',t,104,-12); solo('sinkki',t,76); pluck('luuttu',t,88,0,94); drum(t,100); solo('sackbut',t,60,-12); t+=64
t=refr(t,3)
for n in (45,57,64,69): N('urut',t-8,14,n,80)
N('basso',t,6,45,90); N('tenori',t,6,57,90); N('altto',t,6,64,80); N('sopraano',t,6,69,90); N('kello',t,10,57,100)
tr=[trk([(0,b'\xff\x51\x03'+struct.pack('>I',int(60e6/200))[1:])])]+[trk(e) for e in ev.values()]
open('gaudete.mid','wb').write(b'MThd'+struct.pack('>IHHH',6,1,len(tr),Q)+b''.join(tr))
