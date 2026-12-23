# Verdi: Messa da Requiem, Dies irae, tahdit 1-91, luurankokuorolle ja fantasy-pankille.
# Kuoro ja säestys CPDL:n editiosta (sovitus.py PARTITUURI.mxl). Oma lisä: lopussa palataan tahteihin 11-19 ja päätetään g-molliin.
import sys,re
from lue import score
from apu import Yhtye,kuoro
S=score(sys.argv[1]); PI=S['Piano'][0]
def sota(t,p,v):                                           # isorumpu: runko ja nahka
    Y.n('sota',t,1.6,p,v); Y.n('nahka',t,.2,48,v)
Y=Yhtye({'luut':(14,112,84),'viulu':(41,127,70),'jouhikko':(45,124,52),'laatat':(13,54,36),'pilli':(73,58,88),'skalmeija':(69,62,40),'busine':(57,62,98),
 'sackbut':(58,74,30),'blockwerk':(20,56,64),'teorbi':(33,98,60),'dulciaani':(71,92,54),'nakkarat':(48,127,60),'sota':(117,124,64),'kello':(15,84,64),'nahka':(118,124,64)},7)
# ---- aika: tahti -> sekunnit
Q=60/160; W={44:1.18,74:1.06,75:1.06,**{b:1.1 for b in range(76,90)},90:1.35,91:1.6}
at=[1.0]
for b in range(1,92): at.append(at[-1]+4*Q*W.get(b,1))
def T(t,off=0): i=min(int(t//4),90); return at[i]+(t-4*i)*Q*W.get(i+1,1)+off
def dyn(b): # voimakkuus tahdeittain
    return 1 if b<46 else .9 if b<54 else .9-.05*(b-53) if b<62 else .5 if b<74 else .42
def soita(b0,b1,off=0,G=1):
    for x in PI:
        b=x['bar']
        if not b0<=b<b1: continue
        t=T(x['t'],off); d=T(x['t']+x['d'],off)-t; p=x['p']; pos=x['t']%4; g=dyn(b)*G
        v=(104 if pos%2==0 else 96 if pos%1==0 else 86)*g; top=x['s']==1
        if x['trem']:                                      # orkesterin tremolot
            Y.n('jouhikko',t,d,p,92*g)
            if b<62: [Y.n('viulu',t+k*Q/4,Q/4,p,84*g) for k in range(int(d/(Q/4)+.5))]
        elif x['d']<=.34:                                  # juoksutukset: luut, rebec ja laatat
            Y.n('luut',t,.2,p if p>=57 else p+12,v)
            Y.n('viulu' if p>=55 else 'dulciaani',t,d*1.05,p,v*.95)
            if not x['ch']: Y.n('laatat',t,.2,min(p+12,103),v*.7)
        elif top and x['d']>=2 and p>=79: Y.n('pilli',t,d,p,84*g); Y.n('viulu',t,d,p,80*g)
        elif top and b<74:
            Y.n('busine' if p<=79 else 'skalmeija',t,d*.9,p,v); Y.n('blockwerk',t,d*.92,p,v*.8)
            if p>=62 and x['d']<=1: Y.n('luut',t,.2,p,v*.8)
        elif b<74:
            Y.n('teorbi',t,d*1.05,max(p,31),v); Y.n('sackbut',t,d*.92,p if p>=34 else p+12,v*.9)
            if p<=43: Y.n('dulciaani',t,d*.9,max(p,36),v*.8)
        else: Y.n('teorbi',t,d*1.4,max(p,31),v*1.25); Y.n('jouhikko',t,d*.95,p,v*.8)
    for b in range(b0,b1):                                 # rummut
        g=dyn(b)*G; B=lambda k:T((b-1)*4+k,off)
        if b in (1,2,11,12):
            for k in (0,2): [Y.n('nakkarat',B(k),.5,n,118*g) for n in (43,50)]; Y.n('kello',B(k),3,43,64) if k==0 else 0
            if b>2: [sota(B(k),38,127*g) for k in (1,3)]; [Y.n('nakkarat',B(k),.5,43,110*g) for k in (1,3)]   # Verdin kuuluisat rummuniskut heikoilla tahdinosilla
            else: sota(B(0),40,104*g); sota(B(2),40,104*g)
        elif b in (5,6,7,8,15,16,17,18):
            for k in range(16): Y.n('nakkarat',B(k/4),.2,43,(100 if k%4==0 else 66)*g)
            sota(B(0),40,112*g); sota(B(2),40,92*g)
        elif b in (3,4,13,14,19,20) or 21<=b<54:
            sota(B(0),40,106*g); Y.n('nakkarat',B(0),.4,43,104*g); Y.n('nakkarat',B(2),.4,50,88*g)
        elif b<74: Y.n('nakkarat',B(0),.4,43,96*g); Y.n('nakkarat',B(.5),.3,43,70*g)
        elif b<90: sota(B(0),35,70*g); Y.n('luut',B(1),.2,82,58*g); Y.n('luut',B(3),.2,82,58*g)
soita(1,91)
for b,n in ((21,50),(31,53),(46,43),(62,43),(74,46),(82,48),(86,50),(89,39)): Y.n('kello',T((b-1)*4),10,n,96 if b<62 else 66)
OFF=at[91]-at[10]+1.2; soita(11,20,OFF,1.12)               # oma lopetus
e=T(18*4+1.5,OFF)                                          # tahdin 19 juoksutuksen jälkeen (tahdit 19-20 ensin loppuun)
soita(20,21,OFF,1.12); e=T(20*4,OFF)
for k,(o,l) in enumerate(((0,Q),(2*Q,Q),(4*Q,5.5))):
    for n in (55,58,62,67,70,74): Y.n('busine',e+o,l,n,118); Y.n('blockwerk',e+o,l,n,112); Y.n('luut',e+o,.2,n+12,112)
    for n in (31,43): Y.n('teorbi',e+o,l,n,120); Y.n('sackbut',e+o,l,n+12 if n<34 else n,112)
    for n in (43,50): Y.n('nakkarat',e+o,.6,n,124)
    sota(e+o,38,127); sota(e+o+Q,38,120) if k<2 else 0; Y.n('viulu',e+o,l,79,112); Y.n('skalmeija',e+o,l,86,96)
E=e+4*Q; Y.n('kello',E,12,43,118)
for k in range(24): Y.n('nakkarat',E+.3+k*.11,.2,43,112-k*3)
# ---- kuoro
def fin(s): 
    s=re.sub(r'[^a-z]','',s.lower())
    for a,b in (('ae','e'),('qu','kv'),('y','i'),('c','k')): s=s.replace(a,b)
    return s
def linja(n,o):                                            # jaettu stemma (divisi): 1 = pitkä ääni, 2 = liikkuva
    J=S[n][0]; V2=[x for x in J if x['v']=='2']
    if n=='Tenor':                                         # t. 29-30: alemmalta puuttuvat sanat lähteestä
        for x in V2:
            if x['bar'] in (29,30): x['ly']=[('1','begin','di')] if x['bar']==29 else [('1','end','es')]
    if o==1 or not V2: return [x for x in J if x['v']=='1']
    return sorted(V2+[x for x in J if x['v']=='1' and not any(x['t']<y['t']+y['d']-.01 and y['t']<x['t']+x['d']-.01 for y in V2)],key=lambda x:x['t'])
def tavut(n,o):
    q=[]; L=linja(n,o)
    for a,b in zip(L,L[1:]): assert b['t']>=a['t']+a['d']-.02,(n,o,b['bar'])
    for x in L:
        s=' '.join(l[2] for l in x['ly'][:1]).strip()
        if s: q.append([x['t'],[(x['d'],x['p'])],(' ' if x['ly'][0][1] in ('begin','single') else '')+fin(s),x['bar']])
        elif q and x['t']-(q[-1][0]+sum(d for d,_ in q[-1][1]))<.1: q[-1][1].append((x['d'],x['p']))
        else: q.append([x['t'],[(x['d'],x['p'])],' a',x['bar']])
    out=[]; cur=[]; end=-9; lkm=0
    for t,ns,s,b in q:
        if cur and (t-end>.1 or (lkm>=7 and s[0]==' ')): out.append(cur); cur=[]; lkm=0
        lkm+=1; m=re.match(r'^( ?[^aeiou]*)([aeiou]+)(.*)$',s); a,v,c=m.groups()
        for k,(d,p) in enumerate(ns):
            cur.append((t,d,p,s if len(ns)==1 else (a+v if k==0 else v[-1]+(c if k==len(ns)-1 else '')),b)); t+=d
        end=t
    out.append(cur)
    for q in out:                                          # pitkän sävelen jälkeinen 0,09 s:n tavu ei erotu: alkaa vähän aiemmin
        for i in range(1,len(q)):
            (t,d,p,x,b),(t2,d2,p2,x2,b2)=q[i-1],q[i]
            if d2<=.26 and d>=1.4: q[i-1]=(t,d-.35,p,x,b); q[i]=(t2-.35,d2+.35,p2,x2,b2)
    return out
K={(n,o):tavut(n,o) for n in ('Soprano','Alto','Tenor','Bass') for o in (1,2)}
def saeb(b): return 0 if b<46 else -1 if b<54 else -3 if b<62 else -6 if b<78 else -5
def saie(q,off=0,g=0): return (T(q[0][0],off),saeb(q[0][4])+g,[(s,p,T(t+d,off)-T(t,off)) for t,d,p,s,_ in q])
L=[]; NR={}
def sido(a): return (' ' if a[0]==' ' else '')+''.join(c for c in a if c in 'aeiou')
for n,*v in [('Soprano','luuranko',1.32,.6,1.6,0,-.2,0,0),('Soprano','luuranko',1.42,.8,1.6,-2,-.45,7,11),('Alto','luuranko',1.24,.7,1.6,-1,.2,-4,4),('Alto','luuranko',1.18,.9,1.6,-3,.5,6,14),
 ('Tenor','luuranko',1.10,.8,1.6,0,.3,4,3),('Tenor','luuranko',1.15,1,1.6,-2,.55,-7,12),('Bass','luuranko',1.0,.8,1.6,0,-.1,0,0),('Bass','luuranko',.94,1,1.6,-1,-.5,-5,9),('Bass','luuranko',.86,1,1.6,-1,.05,5,13)]:
    NR[n]=NR.get(n,0)+1; k=K[n,2 if NR[n]==1 else 1]
    P=[saie(q) for q in k]+[saie(q,OFF,1) for q in k if 13<=q[0][4]<=19]
    if NR[n]>1:                                            # stemman ensimmäinen laulaja ääntää kaiken; muut sitovat vokaalit (ei yhteisiä katkoksia)
        P=[(t,g,[(a if m==0 else sido(a),p,d) for m,(a,p,d) in enumerate(q)]) for t,g,q in P]
        v[-1]={'Soprano':38,'Alto':46,'Tenor':42,'Bass':{2:30,3:55}}[n]; v[-1]=v[-1][NR[n]] if n=='Bass' else v[-1]   # ja tulevat vähän perässä
    else:                                                  # sävelen sisäinen s jää pois (dies -> die), ettei kohina katkaise laulua; säkeen ensimmäinen tavu ennallaan
        P=[(t,g,[(re.sub('s$','',a) if 0<m<len(q)-1 else a,p,d) for m,(a,p,d) in enumerate(q)]) for t,g,q in P]
    P.append((E,2,[(' i',{'Soprano':79,'Alto':74,'Tenor':62,'Bass':43}[n],3.6),('re',{'Soprano':79,'Alto':70,'Tenor':62,'Bass':43}[n],1.6)])); L.append((v,P))
for n,s,p,m in (('luurankovahti',2,-.8,8),('vanha_luuranko',2.6,.8,20),('luurankonoita',2.3,-.5,26),('pikkuluuranko',1.8,.6,4),('kuiskaava_luuranko',2.1,0,15)):
    L.append(((n,1,1,s,-9,p,0,m),[saie(q,0,9 if q[0][4]>=78 else -1) for q in K['Soprano',2] if q[-1][1]<4 and max(z[1] for z in q)<9]))
kuoro('kuoro.txt',L); Y.kirjoita('verdi-dies-irae.mid',E+11)
print('kesto %.0f s, paluu %.0f s'%(E+9,at[10]+OFF)); print(' /'.join(''.join(s for *_,s,_ in q) for q in K['Soprano',2][:14]))
