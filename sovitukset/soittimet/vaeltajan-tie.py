# Alkuperäinen vaellusteema, E-doorinen, 6/8. Aikayksikkö: kahdeksasosa.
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
PARTS={'huilu':(74,104,72),'luuttu':(25,98,44),'teorbi':(33,96,64),'rebec':(41,106,84),'gambat':(49,66,64),'harppu':(47,86,34),'keharumpu':(118,112,58),'tiuut':(113,40,90),'liira':(22,46,54),'munkit':(53,56,64)}
ev={}; ch={}
for i,(n,(p,v,pan)) in enumerate(PARTS.items()):
    c=i if i<9 else i+1; ch[n]=c
    ev[n]=[(0,bytes((0xC0|c,p-1))),(0,bytes((0xB0|c,7,v))),(0,bytes((0xB0|c,10,pan)))]
def N(w,t,d,n,v):
    a=max(0,int(t*E8)+random.randint(-5,5)); v=max(1,min(127,v+random.randint(-5,5))); c=ch[w]
    ev[w]+=[(a,bytes((0x90|c,n,v))),(a+max(30,int(d*E8)),bytes((0x80|c,n,0)))]
CH={'Em':(40,(52,59,64,67)),'D':(38,(50,57,62,66)),'A':(45,(52,57,61,64)),'G':(43,(50,55,59,62)),'Bm':(47,(54,59,62,66)),'C':(36,(52,55,60,64)),'B':(47,(54,59,63,66))}
A=['Em','D','A','Em','G','D','A','Em']; B=['G','D','Em','Bm','C','G','A','B']; C=['Em','Em','G','A','C','D','Em','B']
r=0
mA=[(71,2),(76,1),(78,2),(79,1),(78,3),(74,2),(69,1),(73,2),(76,1),(73,1),(71,1),(69,1),(71,5),(r,1),(74,2),(71,1),(79,2),(78,1),(76,1),(74,1),(78,1),(81,3),(79,2),(76,1),(73,2),(74,1),(76,5),(r,1)]
mB=[(83,3),(81,1),(79,1),(78,1),(81,2),(78,1),(74,3),(79,2),(78,1),(76,1),(78,1),(79,1),(78,4),(71,2),(76,2),(72,1),(79,2),(76,1),(74,2),(71,1),(79,3),(81,1),(79,1),(76,1),(73,2),(76,1),(75,3),(78,3)]
mC=[(64,6),(67,4),(69,2),(71,6),(69,3),(73,3),(72,4),(67,2),(69,4),(66,2),(67,3),(66,1),(64,1),(62,1),(63,6)]
def mel(w,t,m,v,tr=0,leg=.93):
    for n,d in m:
        if n: N(w,t,d*leg,n+tr,v+(6 if d>=2 else 0))
        t+=d
def lute(t,c,v):
    b,a=CH[c]
    for i,k in enumerate((0,2,3,1,3,2)): N('luuttu',t+i,1.8,a[k],v+(14 if i in(0,3) else 0))
def bass(t,c,v): N('teorbi',t,2.7,CH[c][0],v); N('teorbi',t+3,2.5,CH[c][0]+7,v-18)
def drum(t,v):
    for o,n,d in ((0,45,0),(2,57,-32),(3,50,-14),(5,57,-28)): N('keharumpu',t+o,.5,n,v+d)
def pad(t,c,v):
    for n in CH[c][1][1:]: N('gambat',t,5.9,n,v)
def harp(t,c,v):
    a=CH[c][1]
    for i,n in enumerate((a[0],a[2],a[3],a[1]+12,a[3],a[2])): N('harppu',t+i,3,n+12,v)
t=0
for c in ('Em','D','A','Em'): lute(t,c,72); t+=6; 
for i in (2,3): bass(i*6,('A','Em')[i-2],85); drum(i*6,70)
def sec(cs,m,lead,full,hv=0):
    global t
    for i,c in enumerate(cs):
        T=t+i*6; lute(T,c,76); bass(T,c,96); drum(T,88 if full else 74)
        if full: pad(T,c,66)
        if hv: harp(T,c,66)
        if full and i%2==0: N('tiuut',T,1,88,60)
    for w,v,tr in lead: mel(w,t,m,v,tr)
    t+=48
sec(A,mA,[('huilu',92,0)],False)
sec(A,mA,[('rebec',88,-12),('huilu',84,0)],True)
sec(B,mB,[('huilu',98,0)],True,1)
# hiljainen välike: kampiliiran borduna, munkit ja harppu
for i,c in enumerate(C):
    T=t+i*6; harp(T,c,82); N('teorbi',T,5.8,CH[c][0],80)
    if i>3:
        for n in CH[c][1][1:]: N('munkit',T,5.8,n,72)
N('liira',t,35.5,52,58); N('liira',t,35.5,59,52); mel('rebec',t,mC,90); t+=48
sec(A,mA,[('huilu',98,0),('rebec',82,-12)],True,1)
for i,c in enumerate(('D','A')): lute(t,c,72); bass(t,c,86); harp(t,c,66); pad(t,c,58); t+=6
for i,n in enumerate((52,59,64,67,71,76)): N('harppu',t+i*.35,8,n,84-i*3); N('luuttu',t+i*.25,8,(40,47,52,55,59,64)[i],78)
N('teorbi',t,8,40,92); N('huilu',t+1,6,76,74); N('keharumpu',t,1,45,80)
tr=[trk([(0,b'\xff\x51\x03'+struct.pack('>I',int(60e6/138))[1:]),(0,b'\xff\x58\x04\x06\x03\x24\x08')])]+[trk(e) for e in ev.values()]
open('vaeltajan-tie.mid','wb').write(b'MThd'+struct.pack('>IHHH',6,1,len(tr),Q)+b''.join(tr))
for m in (mA,mB,mC): assert sum(d for _,d in m)==48
