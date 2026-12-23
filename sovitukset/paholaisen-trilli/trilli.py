# Tartini: sonaatti g-molli "Il trillo del diavolo", finaali. Viulustemma vanhasta painoksesta (vapaa);
# continuo, kuoro, kadenssi ja lopetus omaa sovitusta.
# Merkintä: sävel:kesto, etumerkit sävellajista (b, e = alennettuja), "=" palautus, "#" ylennys, t = trilli, + = kaksoisote.
import random,struct,re
random.seed(5)
STEP={'c':0,'d':2,'e':3,'f':5,'g':7,'a':9,'b':10}; NEXT={'c':'d','d':'e','e':'f','f':'g','g':'a','a':'b','b':'c'}
def pitch(s):
    m=re.match(r'([a-g])([#=]?)(\d)$',s); assert m,s
    l,x,o=m.groups(); p=STEP[l]+(1 if x=='#' or (x=='=' and l in 'be') else 0)+12*(int(o)+1)
    u=STEP[NEXT[l]]+12*(int(o)+1+(l=='b')); return p,max(1,u-p)
def parse(txt,unit,bar):
    o=[]
    for k,b in enumerate(txt.split('|')):
        t=0; L=[]; d=unit
        for w in b.split():
            n,_,x=w.partition(':'); tr=x.endswith('t') or (not x and n.endswith('t'))
            n=n.rstrip('t') if not x else n
            if x.rstrip('t'): d=float(x.rstrip('t'))
            else: d=unit
            if n!='r': L.append((t,d,[pitch(q) for q in n.split('+')],tr))
            t+=d
        assert abs(t-bar)<.01 or not b.strip(),(k+1,b,t); o.append(L)
    return o
G1="""g5:4 g5:2 g5:2 g5:6t f#5:1 g5:1 a5:8 d5:8|e5:4 d5:2 c5:2 b4:6 a4:2 b4:2 a4:2 g4:12|b5:4 a5:2 g5:2 f5:4 e5:4 d5:6 e5:2 f5:8|
g5:11 a5:1 b5:2 a5:1 g5:1 g5:6t f5:1 g5:1 f5:8|g5:11 a5:1 b5:2 a5:1 g5:1 g5:6t f5:1 g5:1 f5:8|
b5:4 b5:2 b5:2 b5:3 c6:1 d6:2 c6:1 b5:1 b5:6t a5:1 g5:1 f5:3t e=5:.5 f5:.5 g5:1.3333 f5:1.3333 e5:1.3334|d5:4 e5:1.3333 d5:1.3333 c5:1.3334 c5:7t b4:1 b4:12 r:4"""
C1='Gm Gm D D|Cm Gm D Gm|Bb Bb Bb F|Eb Eb Cm F|Eb Eb Cm F|Bb Bb Gm F|Bb F Bb Bb'
G2="""a5:4 g5:2 f5:2 e=5:2 f5:2 g5:3 d5:1 c#5:6t d5:1 e=5:1 d5:8|a5:4 g5:2 f5:2 e=5:2 f5:2 g5:3 d5:1 c#5:6t d5:1 e=5:1 d5:8|
d6:4 d6:2 d6:2 d6:6t c6:1 b5:1 b5:6t a5:1 b5:1 a5:6 g5:2|f5:2 e=5:1 f5:1 g5:2 d5:2 e=5:7t d5:1 d5:16|
c5:4 c5:2 c5:2 c5:6 a4:2 b4:6t a4:1 b4:1 a4:6 g4:2|g4:3 a4:1 d4:3 g4:1 e=4:7t d4:1 d4:12 r:4"""
C2='Dm Gm A Dm|Dm Gm A Dm|Dm Gm Gm Dm|Dm A Dm Dm|F F Gm Dm|Gm A Dm Dm'
G3="""d5:4 c5:2 b4:2 a4:2 b4:2 c5:3 g4:1 f#4:6t g4:1 a4:1 g4:8|d5:4 c5:2 b4:2 a4:2 b4:2 c5:3 g4:1 f#4:6t g4:1 a4:1 g4:8|
g5:4 g5:2 g5:2 g5:6t f5:1 e5:1 e5:6t d5:1 e5:1 d5:6 c5:2|b4:2 a4:1 b4:1 c5:2 g4:2 a4:8t g4:16|
f4:4 f4:2 f4:2 f4:6 d4:2 e4:6t d4:1 e4:1 d4:6 c4:2|c4:3 d4:1 g3:3 c4:1 a3:6t g3:2 g3:12 r:4"""
C3='Gm Cm D Gm|Gm Cm D Gm|Gm Cm Cm Gm|Gm D Gm Gm|Bb Bb Cm Gm|Cm D Gm Gm'
A1V="""g5 d5 d5 b4|b4 g4 g4 b4|b4 g4 g4 d4|d4 d4 d4 g4:1 f#4:1|g4 d4 d4 d4|d4:6 b4:1 a4:1|b4 f4 f4 f4|f4:6 c5:1 b=4:1|c5 g4 g4 g4|g4:6 d5|
c5:1 d5:1 b4:1 d5:1 a4:1 d5:1 g4:1 d5:1|f#4+a4+d5 f#4+a4+d5 f#4+a4+d5 d5|c5:1 d5:1 b4:1 d5:1 a4:1 d5:1 g4:1 d5:1|d4+a4+d5 d4+a4+d5 d4+a4+d5 d5|
e5:1 d5:1 e5:1 d5:1 e5 e5|c5:6 c#5|d5:1 c#5:1 d5:1 c#5:1 d5 d5|b4:6 b=4|c5:1 b=4:1 c5:1 b=4:1 c5 c5|
f#4+a4:1 d4:1 g4+b4:1 d4:1 a4+c5:1 d4:1 g4+b4:1 d4:1|f#4+a4:1 d4:1 g4+b4:1 d4:1 a4+c5:1 d4:1 g4+b4:1 d4:1|f#4+a4:1 d4:1 d5:1 c5:1 b4:1 a4:1 g4:1 f#4:1|
f#4:1 g4:1 b=3+d4:1 g3:1 c4+e4:1 g3:1 d4+f4:1 g3:1|c4+e4:1 g3:1 e5:1 d5:1 c5:1 b4:1 a4:1 g#4:1|g#4:1 a4:1 c#4+e=4:1 a3:1 d4+f4:1 a3:1 e=4+g4:1 a3:1|
d4+f4:1 a3:1 a5:1 g5:1 f5:1 e=5:1 d5:1 c#5:1|c#5:1 d5:1 f5:1 e=5:1 d5:1 c5:1 b4:1 a4:1|a4:1 b4:1 d5:1 c5:1 b4:1 a4:1 g4:1 f#4:1|f#4:1 g4:1 b4:1 a4:1 g4:1 f4:1 e=4:1 d4:1|
c#4:1 b=3:1 a3:4 e=4:2t|e=4:8t|e=4:6t f4:2t|f4:8t|f4:6t a4:2t|a4:8t|a4:6t b4:2t|b4:8t|b4:6t b=4:2t|b=4:8t|b=4:6t c5:2t|c5:8t|c5:6t e=5:2t|e=5:8t|e=5:6t f5:2t|f5:8t|f5:6t g5:2t|g5:8t|g5:8t"""
A1W="""r:8|r:6 g4|g4 d4 d4 b3|b3 g3 g3 r|r g3:1 a3:1 b3:1 g3:1 b3:1 c4:1|r:8|r b3:1 c4:1 d4:1 b3:1 d4:1 e4:1|r:8|r c4:1 d4:1 e4:1 c4:1 e4:1 f4:1|r:8|r:8|r:8|r:8|r:8|
r:6 g4|a4:1 g4:1 a4:1 g4:1 a4 r|r:6 f#4|g4:1 f#4:1 g4:1 f#4:1 g4 r|r:6 e=4|r:8|r:8|r:8|r:8|r:8|r:8|r:8|r:8|r:8|r:8|r:6 a3|
a3 c#4 c#4 e=4|e=4 a3 a3 a3|a3 d4 d4 f4|f4 a3 a3 d4|d4 f#4 f#4 a4|a4 d4 d4 d4|d4 g4 g4 b4|b4 d4 d4 e=4|e=4 g#4 g#4 b=4|b=4 e=4 e=4 e=4|e=4 a4 a4 c5|c5 e=4 e=4 a4|a4 c#5 c#5 e=5|e=5 a4 a4 a4|a4 d5 d5 f5|f5 a4 a4 a4|a4 e=5 e=5 g5|r:8"""
H1='Gm Gm Gm Gm Gm Gm Bb Bb Cm Gm D D D D Cm F D Gm C D D D G Cm A Dm Dm Gm Gm A A A Dm Dm D D Gm Gm E E Am Am A A Dm Dm A A'
A2V="""d6 a5 a5 f5|f5 d5 d5 f5|f5 d5 d5 a4|a4 f4 f4 d5:1 c#5:1|d5 a4 a4 a4|a4:6 f5:1 e=5:1|f5 c5 c5 c5|c5:6 g5:1 f#5:1|g5 d5 d5 d5|d5:6 d5|
e5:6 e5|d5:6 d5|c5:6 c5|b4:6 g4+b4:1 d4:1|f#4+a4:1 d4:1 g4+b4:1 d4:1 a4+c5:1 d4:1 g4+b4:1 d4:1|a4:6 g4+b4:1 d4:1|f#4+a4:1 d4:1 g4+b4:1 d4:1 a4+c5:1 d4:1 g4+b4:1 d4:1|a4:6 d5:1 c5:1|
b=4:1 c5:1 d5:1 e5:1 f5:1 g#5:1 g5:1 f5:1|e5:1 d5:1 c5:1t b=4:1 c5:1 e5:1 b4:1 e5:1|a4:1 c5:1 e5:1 g5:1 f5:1 a5:1 c6:1 e5:1|d5:1 c5:1 b4:1t a4:1 b4:1 d5:1 a4:1 d5:1|
g4:1 b4:1 d5:1 f5:1 e5:1 g5:1 b5:1 d5:1|c5:1 b4:1 a4:1t g4:1 a4:1 c5:1 g4:1 c5:1|f#4:1 a4:1 c5:1 e5:1 d5:1 f#5:1 a5:1 c5:1|b4:1t a4:1 g4:1t f#4:1 g4 d4:2t|
d4:8t|d4:6t e4:2t|e4:8t|e4:6t e=4:2t|e=4:8t|e=4:6t f4:2t|f4:8t|f4:6t a4:2t|a4:8t|a4:6t b4:2t|b4:8t|b4:6t c5:2t|c5:8t|c5:8t"""
A2W="""r:8|r:6 d5|d5 a4 a4 f4|f4 d4 d4 r|r d4:1 e=4:1 f4:1 d4:1 f4:1 g4:1|r:8|r f4:1 g4:1 a4:1 f4:1 a4:1 b4:1|r:8|r g4:1 a4:1 b4:1 g4:1 b4:1 c5:1|r:8|
d5 c5:1 b=4:1 c5 c5|c5 b4:1 a4:1 b4 b4|b4 a4:1 g4:1 a4 a4|a4 g4:1 f#4:1 g4 r|r:8|f#4 e=4:1 f#4:1 d4 r|r:8|f#4 e=4:1 f#4:1 d4 r|r:8|r:8|r:8|r:8|r:8|r:8|r:8|r:6 g3|
g3 b=3 b=3 d4|d4 g3 g3 g3|g3 c4 c4 e4|e4 g3 g3 a3|a3 c#4 c#4 e=4|e=4 a3 a3 a3|a3 d4 d4 f4|f4 a3 a3 d4|d4 f#4 f#4 a4|a4 d4 d4 d4|d4 g4 g4 b4|b4 d4 d4 d4|d4 a4 a4 c5|r:8"""
H2='Dm Dm Dm Dm Dm Dm F F Gm Gm Cm Bb F Gm D D D D G Cm F Bb Eb Cm D Gm G G Cm Cm A A Dm Dm D D Gm Gm D D'
A3V="""g5 g5 g5 g5|g5 g5 g5 g5:1 f#5:1|g5 g5 g5 g5|g5 g5 g5 g5:1 f#5:1|g5 g5 g5 g5|g5 b4 b4 d4:1 c4:1|d4:4 d4:4|d4:6 d5:2t|d5:8t|d5:6t d5:2t|d5:8t|d5:6t d5:2t|d5:8t|d5:6t d5:2t|d5:8t|d5:6t d5|
e5:1 d5:1 e5:1 d5:1 e5:1 d5:1 c5:1 b4:1|a4:1t g4:1 f4:1 e=4:1 f4:1 a4:1 b4:1 c#5:1|d5:1 c#5:1 d5:1 c#5:1 d5:1 c5:1 b4:1 a4:1|g4:1t f4:1 e4:1 d4:1 e4:1 g4:1 a4:1 b=4:1|
c5:1 b=4:1 c5:1 b=4:1 c5:1 b4:1 a4:1 g4:1|f#4:1 e=4:1 d4:1 e=4:1 d4:1 a5:1 g5:1 f#5:1|g5:1 d5:1 b4:1 d5:1 g4:1 e5:1 d5:1 c#5:1|d5:1 a4:1 f#4:1 a4:1 d4:1 a4:1 g4:1 f#4:1|g4:1 d4:1 b3:1 d4:1 g3:1 a3:1 b3:1 c4:1|
d4:5 g4+b4:1 f#4+a4:1 g4+b4:1|a4+c5:1 g4+b4:1 f#4+a4:1 g4+b4:1 a4+c5:1 g4+b4:1 f#4+a4:1 g4+b4:1|d4 d4 d4:1 g4+b4:1 f#4+a4:1 g4+b4:1|a4+c5 g4+b4 a4+c5 g4+b4|d4:8"""
A3W="""r d5 d5 b4|b4 g4 g4 r|r e5 e5 c5|c5 g4 g4 r|r d5 d5 b4|b4 g4 g4 r|b3:1 a3:1 g3:1 a3:1 b3:1 g3:1 b3:1 c4:1|r:8|r a4 a4 f#4|f#4 d4 d4 r|r b4 b4 g4|g4 d4 d4 r|r a4 a4 f#4|f#4 d4 d4 r|r b4 b4 g4|g4 d4 d4 r|
r:8|r:8|r:8|r:8|r:8|r:8|r:8|r:8|r:8|r:8|r:8|r:8|r:8|r:8"""
H3='Gm Gm Cm Cm Gm Gm Gm D D D Gm Gm D D Gm Gm Cm Dm Dm G Cm D Gm D Gm D D D D D'
CHD={'Gm':(43,(7,10,2)),'D':(38,(2,6,9)),'Cm':(36,(0,3,7)),'Bb':(34,(10,2,5)),'F':(41,(5,9,0)),'Eb':(39,(3,7,10)),'Dm':(38,(2,5,9)),'A':(33,(9,1,4)),'G':(43,(7,11,2)),'C':(36,(0,4,7)),'E':(40,(4,8,11)),'Am':(33,(9,0,4))}
# ---------------------------------------------------------------- soittimet
Q=480; TPS=1000                                     # tikkiä sekunnissa (tempo 480000 us/neljäsosa, 480 tikkiä)
P={'viulu':(41,127,60),'viulu2':(41,108,72),'trilli':(41,122,52),'luut':(14,74,88),'teorbi':(33,86,64),'klaveeri':(7,70,40),'gamba':(44,62,70),
   'urut':(17,33,64),'kello':(15,76,64),'keha':(118,80,56),'sota':(118,127,66),'tiuut':(113,46,96)}
ev={}; ch={}
for i,(n,(p,v,pan)) in enumerate(P.items()):
    c=i if i<9 else i+1; ch[n]=c; ev[n]=[(0,bytes((0xC0|c,p-1))),(0,bytes((0xB0|c,7,v))),(0,bytes((0xB0|c,10,pan)))]
def N(w,t,d,n,v):
    a=int(t*TPS); v=max(1,min(127,int(v)+random.randint(-3,3))); c=ch[w]
    ev[w]+=[(a,bytes((0x90|c,n,v))),(a+max(25,int(d*TPS)),bytes((0x80|c,n,0)))]
def bend(t,st):
    x=max(0,min(16383,int(8192+8191*st/2))); ev['trilli'].append((int(t*TPS),bytes((0xE0|ch['trilli'],x&127,x>>7))))
def trill(t,d,p,up,v,hz=13.5):                      # yksi pitkä jousenveto, sormi lyö taivutuksena
    N('trilli',t,d*.985,p,v); bend(t-.002,0); x=t+(.06 if d>.3 else 0); on=True; k=0
    while x<t+d-.03:
        h=hz*(.75+.25*min(1,k/8)) if d>.6 else hz
        bend(x,up if on else 0); x+=.5/h; on=not on; k+=1
    bend(t+d-.02,0)
def violin(bars,t,u,bar,v,vo='viulu',dyn=None,leg=.94):
    for k,L in enumerate(bars):
        g=v+(dyn(k) if dyn else 0)
        for a,d,ps,tr in L:
            if tr: trill(t+(k*bar+a)*u,d*u,ps[0][0],ps[0][1],g+4)
            else:
                for q,_ in ps: N(vo,t+(k*bar+a)*u,d*u*(leg if d*u>.13 else 1.02),q,g+(6 if a%4==0 else 0)-(8 if len(ps)>1 else 0))
def tri(c,lo): return sorted(lo+((x-lo)%12) for x in CHD[c][1])
KU={}                                               # kuoro: laulaja -> säkeet
def choir(t,d,c,syl,g=0):
    b,pc=CHD[c]; top=tri(c,62); mid=tri(c,50)
    for w,n in (('sopraano',top[2]),('altto',top[0]),('tenori',mid[1]),('basso',b+12 if b<38 else b)): KU.setdefault(w,[]).append((t,g,[(syl,n,d)]))
T=1.5
def grave(txt,cs,first):
    global T
    u=60/46/8; bars=parse(txt,4,32); violin(bars,T,u,32,98,leg=.97)
    for k,b in enumerate(cs.split('|')):
        q=b.split(); i=0
        while i<4:
            j=i
            while j<4 and q[j]==q[i]: j+=1
            t=T+(k*32+i*8)*u; d=(j-i)*8*u; c=q[i]; r=CHD[c][0]
            N('teorbi',t,d,r,92); N('gamba',t,d*.97,r+12 if r<38 else r,72)
            for m,n in enumerate(tri(c,55)): N('klaveeri',t+m*.045,d,n,74); N('urut',t,d*.98,n,62)
            choir(t,d*.96,c,(' uu',' oo')[k%2],-3); i=j
    T+=len(bars)*32*u
def allegro(V,W,H,pick,trills,rit=False):
    global T
    u=60/126/4; H=H.split(); v=parse(V,2,8); w=parse(W,2,8); assert len(v)==len(w)==len(H),(len(v),len(w),len(H))
    a=0
    for L in parse(pick,2,2): 
        for x,d,ps,tr in L: N('viulu',T+x*u,d*u,ps[0][0],94)
    T+=2*u; t0=T
    dyn=lambda k:-6 if k<8 else min(14,(k-trills[0])*1) if trills[0]<=k<trills[1] else 2
    violin(v,T,u,8,92,dyn=dyn); violin(w,T,u,8,86,'viulu2',dyn)
    for k,c in enumerate(H):
        t=T+k*8*u; b,_=CHD[c]; ch3=tri(c,57); tr=trills[0]<=k<trills[1]
        if tr:                                       # trillin alla: syke, urkupiste ja kuoro
            f=(k-trills[0])/(trills[1]-trills[0])
            N('sota',t,.4,33,64+44*f); N('sota',t+2*u,.3,33,40+30*f); N('gamba',t,8*u*.98,b+12 if b<38 else b,58+36*f)
            N('teorbi',t,8*u,b,70+26*f)
            for m,o in enumerate((2,4,6)): N('klaveeri',t+o*u,2*u,ch3[m%3],52+34*f)
            if (k-trills[0])%2==0 and k+1<len(H):
                SY=(' di','a','vo','lo'); choir(t,8*u*.95,c,SY[((k-trills[0])//2%2)*2],-5+7*f); choir(t+8*u,8*u*.95,H[k+1],SY[((k-trills[0])//2%2)*2+1],-5+7*f)
                for x in ('vahti','vanha','noita'): KU.setdefault(x,[]).append((t+{'vahti':0,'vanha':.05,'noita':.1}[x],-1+5*f,[(s,50,4*u) for s in SY]))
        else:
            N('teorbi',t,3.6*u,b,92); N('teorbi',t+4*u,3.6*u,b+7 if b<41 else b-5,80)
            for o in (2,6):
                for n in ch3: N('klaveeri',t+o*u,1.6*u,n,70)
            N('keha',t,.3,45,72); N('keha',t+4*u,.3,57,50); N('keha',t+6*u,.2,57,40)
            for x,d,ps,_ in v[k]:
                if d<=1: N('luut',t+x*u,.2,ps[-1][0]+12 if ps[-1][0]<72 else ps[-1][0],78)
    T+=len(v)*8*u
N('kello',.1,8,43,96)
grave(G1,C1,1); allegro(A1V,A1W,H1,'g5:2',(29,48)); T+=.25; N('kello',T,8,38,90)
grave(G2,C2,0); allegro(A2V,A2W,H2,'d6:2',(26,40)); T+=.25; N('kello',T,8,43,90)
grave(G3,C3,0); allegro(A3V,A3W,H3,'g5:1 f#5:1',(8,16))
# ---------------------------------------------------------------- oma kadenssi: paholainen soittaa yksin
t=T; N('sota',t,2,33,110); N('gamba',t,3,38,70)
def run(ns,step,v=96):
    global t
    for k,n in enumerate(ns): N('viulu',t,step*1.05,n,v+(k%4==0)*8); N('luut',t,.2,n if n>=60 else n+12,70); t+=step
t+=.8; run([50+12+x for x in (0,6,9,12,15,18,21,24)],.13); trill(t,1.6,86,1,104); t+=1.7
run([86,85,84,82,81,79,78,75,74,72,70,69,67,66,63,62],.1); t+=.35
run([55,62,70,79,78,70,62,55, 57,63,72,81,80,72,63,57, 58,64,73,82,81,73,64,58],.095,100)
x=t                                                  # kaksoistrilli: ylhäällä soi trilli, alla luut askeltavat kromaattisesti ylös
trill(t,6.6,81,1,112,15); st=.42
for k,n in enumerate((62,63,64,65,66,67,68,69,70,71,72,73,74,75,76,77,78)):
    N('viulu2',t,st*.9,n,88+k*2); N('luut',t,.2,n+12,76+k*2); N('sota',t,.3,33,50+k*4); t+=st; st*=.925
LAUGH=[('nauraja1',x+1.2,0,'[nauru]'),('nauraja2',x+3.4,1,'[nauru]')]
t=x+6.7; run([78,79,81,82,84,85,86],.07,108); N('kello',t,10,43,112)
# lopetus: teema kerran koko yhtyeellä ja kadenssi
u=60/126/4; V=parse('g5 d5 d5 b4|b4 g4 g4 g5|e5 c5 c5 g4|f#4+a4+d5 f#4+a4+d5 f#4+a4+d5 d5|g5 d5 d5 b4|c5 e5 d5 f#4|g4:2 b4:2 d5:2 g5:2',2,8); H='Gm Gm Cm D Gm D Gm'.split()
violin(V,t,u*1.05,8,108); u*=1.05
for k,c in enumerate(H):
    a=t+k*8*u; b=CHD[c][0]
    N('sota',a,.6,33,112); N('sota',a+4*u,.4,33,86); N('teorbi',a,4*u,b,108); N('teorbi',a+4*u,4*u,b,96); N('gamba',a,8*u,b+12 if b<38 else b,92); N('tiuut',a,1,86,90)
    for n in tri(c,57): N('urut',a,7.8*u,n,96); [N('klaveeri',a+o*u,1.8*u,n,92) for o in (0,2,4,6)]
    choir(a,7.6*u,c,(' di','a','vo','lo')[k%4],3)
    for o in (0,2,4,6): N('luut',a+o*u,.2,tri(c,72)[o//2%3],100)
t+=7*8*u; N('teorbi',t,5,43,116); N('gamba',t,4.5,43,96); N('kello',t,12,43,118); N('sota',t,2,33,124); N('tiuut',t,1,86,100); N('viulu',t,4.2,79,110); N('viulu2',t,4.2,67,104)
for m,n in enumerate((55,62,67,70,74,79)): N('klaveeri',t+m*.05,4,n,100); N('urut',t,4.4,n,96); N('luut',t+m*.07,.2,n+12 if n<76 else n,104)
choir(t,4.2,'Gm',' aa',4); END=t+9
LAUGH.append(('nauraja2',t+5.2,-5,'[nauru]'))
VO={'sopraano':('luuranko',1.32,.8,1.4,-2,-.2,0,0),'altto':('luuranko',1.22,.8,1.4,-3,.35,-5,6),'tenori':('luuranko',1.1,.9,1.4,-2,.2,5,4),'basso':('luuranko',.95,.8,1.4,-1,-.35,0,8),
 'vahti':('luurankovahti',1,1,1.9,-5,-.7,0,0),'vanha':('vanha_luuranko',1,1,2.4,-6,.7,0,0),'noita':('luurankonoita',1,1,2.1,-6,0,0,0),'nauraja1':('luuranko',.95,1,1,0,-.5,0,0),'nauraja2':('luuranko',1.3,1,1,-2,.5,0,0)}
f=open('kuoro.txt','w')
for n,v in VO.items():
    f.write('V\t'+'\t'.join(map(str,v))+'\n')
    for a,g,o in KU.get(n,[]): f.write('P\t%f\t%.1f\t'%(a,g)+'\t'.join('%s;%s;%f'%(s,h,d) for s,h,d in o)+'\n')
    for w,a,g,s in LAUGH:
        if w==n: f.write('S\t%f\t%s\t%s\n'%(a,g,s))
f.close()
def vlq(n):
    o=[n&127]; n>>=7
    while n: o.append(n&127|128); n>>=7
    return bytes(reversed(o))
def trk(e):
    e=sorted(e,key=lambda e:(e[0],{0x80:0,0xE0:1}.get(e[1][0]&0xF0,2) if e[0] else 0)); o=b''; l=0
    for a,b in e: o+=vlq(max(0,a)-l)+b; l=max(0,a)
    return b'MTrk'+struct.pack('>I',len(o)+4)+o+b'\0\xff\x2f\0'
ev['kello'].append((int(END*TPS),bytes((0xB0|ch['kello'],91,70))))
open('paholaisen-trilli.mid','wb').write(b'MThd'+struct.pack('>IHHH',6,1,len(ev)+1,Q)+trk([(0,b'\xff\x51\x03'+struct.pack('>I',480000)[1:])])+b''.join(map(trk,ev.values())))
print('kesto %.1f s, kadenssi %.1f s, trillit'%(END,T))
