# Greensleeves (perinteinen, 1500-luku), oma sovitus, A-molli/doorinen, 6/8. Aikayksikkö: kahdeksasosa.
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
PARTS={'nokka':(75,62,88),'huilu':(74,104,72),'luuttu':(25,98,44),'teorbi':(33,96,64),'rebec':(41,106,84),'gambat':(49,66,64),'harppu':(47,124,34),'keharumpu':(118,112,58),'tiuut':(113,40,90),'munkit':(53,40,64)}
ev={}; ch={}
for i,(n,(p,v,pan)) in enumerate(PARTS.items()):
    c=i if i<9 else i+1; ch[n]=c
    ev[n]=[(0,bytes((0xC0|c,p-1))),(0,bytes((0xB0|c,7,v))),(0,bytes((0xB0|c,10,pan)))]
def N(w,t,d,n,v):
    a=max(0,int(t*E8)+random.randint(-5,5)); v=max(1,min(127,v+random.randint(-5,5))); c=ch[w]
    ev[w]+=[(a,bytes((0x90|c,n,v))),(a+max(30,int(d*E8)),bytes((0x80|c,n,0)))]

# sointu: basso, neljä ääntä; vaihtuu joka kolmas kahdeksasosa
CH={'Am':(45,(52,57,60,64)),'G':(43,(50,55,59,62)),'E':(40,(52,56,59,64)),'C':(36,(52,55,60,64)),'A':(45,(52,57,61,64))}
VC='Am Am G G Am Am E E Am Am G G Am E Am Am'.split()
KC='C C G G Am Am E E C C G G Am E Am Am'.split()
A,B,C,D,E,Fs,G,Gs=69,71,72,74,76,78,79,68
g,e,fs=67,64,66
V=[(C,2),(D,1),(E,1.5),(Fs,.5),(E,1),(D,2),(B,1),(g,1.5),(A,.5),(B,1),(C,2),(A,1),(A,1.5),(Gs,.5),(A,1),(B,2),(Gs,1),(e,2),(A,1),
   (C,2),(D,1),(E,1.5),(Fs,.5),(E,1),(D,2),(B,1),(g,1.5),(A,.5),(B,1),(C,1.5),(B,.5),(A,1),(Gs,1.5),(fs,.5),(Gs,1),(A,3),(A,3)]
K=[(G,3),(G,1.5),(Fs,.5),(E,1),(D,2),(B,1),(g,1.5),(A,.5),(B,1),(C,2),(A,1),(A,1.5),(Gs,.5),(A,1),(B,2),(Gs,1),(e,3),
   (G,3),(G,1.5),(Fs,.5),(E,1),(D,2),(B,1),(g,1.5),(A,.5),(B,1),(C,1.5),(B,.5),(A,1),(Gs,1.5),(fs,.5),(Gs,1),(A,3),(A,3)]
assert sum(d for _,d in V)==48 and sum(d for _,d in K)==48
def mel(w,t,m,v,tr=0,up=False):
    m=list(m)
    if up: m[-1]=(A,2); m.append((A,1))      # kohotahti seuraavaan säkeistöön
    for n,d in m:
        N(w,t,d*.94,n+tr,v+(5 if d>=2 else -4 if d<1 else 0)); t+=d
def lute(t,c,v):
    a=CH[c][1]
    for i,k in enumerate((0,2,3) if int(t/3)%2==0 else (1,3,2)): N('luuttu',t+i,2.2,a[k],v+(14 if i==0 else 0))
def pad(t,cs,v):                              # sama sointu sidotaan
    i=0
    while i<16:
        j=i
        while j<16 and cs[j]==cs[i]: j+=1
        for n in CH[cs[i]][1][1:]: N('gambat',t+i*3,(j-i)*3-.1,n,v)
        i=j
def sec(t,cs,bv=0,dv=0,pv=0,hv=0,lv=76,bells=0):
    for i,c in enumerate(cs):
        T=t+i*3; b=CH[c][0]
        if lv: lute(T,c,lv)
        if bv: N('teorbi',T,2.8,b,bv-(12 if i%2 else 0))
        if dv:
            for o,n,d in (((0,45,0),(2,57,-30)) if i%2==0 else ((0,50,-14),(2,57,-26))): N('keharumpu',T+o,.5,n,dv+d)
        if hv:
            a=CH[c][1]
            for k,n in enumerate((a[0],a[2],a[3])): N('harppu',T+k,3,n+12,hv)
        if bells and i%4==0: N('tiuut',T,1,93,58)
    if pv: pad(t,cs,pv)
t=0
for c in ('Am','Am','E','Am'): lute(t,c,72); t+=3
N('huilu',t-1,.94,A,82)
sec(t,VC,bv=0,lv=78); mel('huilu',t,V,90); t+=48                               # 1. säkeistö: huilu ja luuttu
sec(t,KC,bv=88,lv=78); mel('huilu',t,K,96,up=False); N('rebec',t+47,.94,A,84); t+=48
sec(t,VC,bv=92,dv=80,pv=62); mel('rebec',t,V,92); t+=48                       # 2.: rebec, gambat, rumpu
sec(t,KC,bv=96,dv=90,pv=68,hv=44,bells=1); mel('rebec',t,K,92); mel('huilu',t,K,94); N('harppu',t+47,2,A,84); t+=48
sec(t,VC,bv=70,lv=0,pv=0); mel('harppu',t,V,118); mel('harppu',t,V,80,12)       # 3.: harppu ja munkit
for i in range(0,16,2):
    c=VC[i]
    for n in CH[c][1][1:]: N('munkit',t+i*3,5.8 if VC[i+1]==c else 2.9,n,66)
    if VC[i+1]!=c:
        for n in CH[VC[i+1]][1][1:]: N('munkit',t+i*3+3,2.9,n,66)
t+=48
sec(t,KC,bv=100,dv=96,pv=72,hv=46,bells=1); mel('huilu',t,K,98); mel('rebec',t,K,90,-12); mel('nokka',t,K,78,12); t+=48
for i,n in enumerate((45,52,57,61,64,69)): N('luuttu',t+i*.25,7,n,84); N('harppu',t+.2+i*.3,8,n+12,82-i*3)   # A-duuri, pikardinen terssi
N('teorbi',t,7,45,94); N('huilu',t,6,A,80); N('keharumpu',t,1,45,84)
for n in (57,61,64): N('gambat',t,6,n,60)
tr=[trk([(0,b'\xff\x51\x03'+struct.pack('>I',int(120e6/172))[1:]),(0,b'\xff\x58\x04\x06\x03\x24\x08')])]+[trk(e) for e in ev.values()]
open('greensleeves.mid','wb').write(b'MThd'+struct.pack('>IHHH',6,1,len(tr),Q)+b''.join(tr))
