# Mozart: Dies irae, KV 626 (Breitkopf 1877 / Mutopia, CC0). Sovitus luurankokuorolle ja midisidiousin fantasy-pankille.
import random,struct,re
from lue import tracks,part
random.seed(7); Q=480; SEC=60/84/2                 # neljäsosa sekunteina (puolinuotti = 84)
T=tracks()
P={'luut':(14,127,84),'rebec':(41,112,74),'laatat':(13,74,40),'psalttari':(46,112,30),'dulcimer':(1,54,52),'krummhorn':(72,42,92),'dulciaani':(71,56,56),
   'busine':(57,56,96),'nakkarat':(48,127,60),'sotarumpu':(117,127,66),'blockwerk':(20,62,64),'teorbi':(33,84,64),'kello':(15,70,64)}
ev={}; ch={}
for i,(n,(p,v,pan)) in enumerate(P.items()):
    c=i if i<9 else i+1; ch[n]=c; ev[n]=[(0,bytes((0xC0|c,p-1))),(0,bytes((0xB0|c,7,v))),(0,bytes((0xB0|c,10,pan)))]
A0=1.0                                             # neljäsosa ennen alkua
def N(w,t,d,n,v):
    a=int((t+A0)*Q)+random.randint(-5,5); v=max(1,min(127,int(v)+random.randint(-5,5))); c=ch[w]
    ev[w]+=[(a,bytes((0x90|c,n,v))),(a+max(25,int(d*Q)),bytes((0x80|c,n,0)))]
def acc(t): return 100 if t%4==0 else 92 if t%2==0 else 82 if t%1==0 else 70
def merge(L):                                      # tremolo -> pitkä ääni jousille
    o=[]
    for t,d,p in L:
        if o and o[-1][2]==p and abs(o[-1][0]+o[-1][1]-t)<.02: o[-1][1]+=d
        else: o.append([t,d,p])
    return o
def play(w,L,g=1,tr=0,leg=.92):
    for t,d,p in L: N(w,t,d*leg,p+tr,acc(t)*g)
play('luut',T['violinoA']); play('rebec',merge(T['violinoA']),.95,leg=.98)
play('laatat',T['violinoB']); play('psalttari',merge(T['violinoB']),.95,leg=1.2)
play('dulcimer',T['viola'],.95,leg=1.2)
play('krummhorn',T['corniDiBassetto']); play('dulciaani',T['fagotti']); play('busine',T['trombe'],leg=.8)
play('nakkarat',T['timpani'],1.3); play('sotarumpu',[(t,d,p-10) for t,d,p in T['timpani'] if t%1==0],1.3)
play('blockwerk',T['organo'],.9,leg=.98); play('teorbi',[(t,d,p) for t,d,p in T['organo'] if p>=33],1,-12 if 0 else 0,1.1)
for bar,n in ((1,50),(10,53),(22,57),(31,48),(40,57),(57,50),(68,50)): N('kello',(bar-1)*4,12,n,100)
# ---- kuoro
LAT=[('solv','sol'),('die','di'),('quand','kvan'),('ae','e'),('qu','kv'),('x','ks'),('c','k')]
def fin(s):
    sp=' ' if s[0]==' ' else ''; s=s.strip()
    for a,b in LAT[:3]:
        if s==a: s=b
    for a,b in LAT[2:]: s=s.replace(a,b)
    return sp+s
def lines(name):
    o,w,_=part(name); it=iter(w); q=[]
    for t,d,p,sl in o:
        if not sl: q.append([t,[(d,p)],fin(next(it))])
        else: q[-1][1].append((d,p))
    out=[]; cur=[]; end=None
    for t,ns,s in q:
        if cur and (t-end>.4 or (len(cur)>=7 and s[0]==' ')): out.append(cur); cur=[]
        x=t
        if len(ns)==1: cur.append((x,ns[0][0],ns[0][1],s))
        else:                                       # melisma: vokaali kantaa
            m=re.match(r'^( ?[^aeiouy]*)([aeiouy]+)(.*)$',s); a,v,b=m.groups()
            for k,(d,p) in enumerate(ns): cur.append((x,d,p,(a+v) if k==0 else v+(b if k==len(ns)-1 else ''))); x+=d
        end=t+sum(d for d,_ in ns)
    out.append(cur); return out
S={n:lines(n) for n in ('soprano','alto','tenore','basso')}
W=('luurankovahti','vanha_luuranko','luurankonoita','pikkuluuranko','kuiskaava_luuranko')
V=[('soprano','luuranko',1.32,.6,1.6,0,-.2,0,0),('soprano','luuranko',1.42,.8,1.6,-2,-.45,7,11),
   ('alto','luuranko',1.24,.7,1.6,-1,.2,-4,4),('alto','luuranko',1.18,.9,1.6,-3,.5,6,14),
   ('tenore','luuranko',1.10,.8,1.6,0,.3,4,3),('tenore','luuranko',1.15,1,1.6,-2,.55,-7,12),
   ('basso','luuranko',1.0,.8,1.6,0,-.1,0,0),('basso','luuranko',.94,1,1.6,-1,-.5,-5,9),('basso','luuranko',.86,1,1.6,-1,.05,5,13)]
V+=[('kuiskaus',n,1,1,s,-9,p,0,m) for n,s,p,m in zip(W,(2,2.6,2.3,1.8,2.1),(-.8,.8,-.5,.6,0),(8,20,26,4,15))]
f=open('kuoro.txt','w')
def phrase(q,g): f.write('P\t%f\t%s\t'%((q[0][0]+A0)*SEC,g)+'\t'.join('%s;%s;%f'%(s,p,d*SEC) for _,d,p,s in q)+'\n')
for part_,*v in V:
    f.write('V\t'+'\t'.join(map(str,v))+'\n')
    if part_!='kuiskaus':
        for q in S[part_]: phrase(q,0)
    else:                                           # kuiskaajat: sopraanon sanat, tahdeissa 40-50 basson "quantus tremor"
        for q in S['soprano']: phrase(q,-2)
        for q in S['basso']:
            if 39*4<=q[0][0]<50*4: phrase(q,5)
        phrase([(270,1,50,' di'),(271,1,50,'es'),(272,1,50,' il'),(273,2,50,'la')],3)
f.close()
def vlq(n):
    o=[n&127]; n>>=7
    while n: o.append(n&127|128); n>>=7
    return bytes(reversed(o))
def trk(e):
    e=sorted(e,key=lambda e:(e[0],e[1][0]&0xF0==0x90)); o=b''; l=0
    for t,b in e: o+=vlq(max(0,t)-l)+b; l=max(0,t)
    return b'MTrk'+struct.pack('>I',len(o)+4)+o+b'\0\xff\x2f\0'
ev['kello'].append((int(280*Q),bytes((0xB0|ch['kello'],91,70))))
open('dies.mid','wb').write(b'MThd'+struct.pack('>IHHH',6,1,len(ev)+1,Q)+trk([(0,b'\xff\x51\x03'+struct.pack('>I',int(SEC*1e6))[1:])])+b''.join(map(trk,ev.values())))
print(''.join(s for q in S['soprano'][:9] for *_,s in q)); print(sum(map(len,S.values())),'säettä')
