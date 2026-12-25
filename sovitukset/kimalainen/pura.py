# Lukee Kimalaisen lennon ABC-tiedoston (nokkahuilu ja piano, e-molli) -> nuotit.json alkuperäisessä a-mollissa.   python3 pura.py x.abc nuotit.json
# Rivi: [alku, kesto, korkeus, merkit, rooli 0 kimalainen / 1 oikea käsi / 2 vasen käsi, tahti]
import sys,re,json
AANI={}; v=None
for r in open(sys.argv[1],encoding='utf-8'):
    r=re.sub(r'%.*','',r).strip()
    m=re.match(r'V:(\d)',r)
    if m: v=m[1]; AANI.setdefault(v,''); continue
    if v and not re.match(r'[A-Zw]:',r): AANI[v]+=' '+r
PER=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11); MER={'^^':2,'^':1,'=':0,'_':-1,'__':-2}
NU=r"(\^\^|\^|__|_|=)?([A-Ga-g])([,']*)"; KE=r"(\d*)(/*)(\d*)"
def kesto(a,b,c): return (int(a) if a else 1)/((int(c) if c else 2**len(b)) if b else 1)*.5
def rooli(v,b):                                              # kimalainen vaihtaa välillä viivastoa
    if v=='3': return 0 if 51<=b<=55 else 2
    if v=='1': return 1 if 51<=b<=58 else 0
    return 0 if v=='2' and (b in(5,6) or 56<=b<=58) else 1
N=[]; PIT={}
for v,s in AANI.items():
    s=re.sub(r'!([^!]*)!',lambda m:'~' if m[1]=='>' else '',s); s=re.sub(r'"[^"]*"|\[[A-Z]:[^\]]*\]|[()]','',s)
    t=0; b=1; muu={}; sido={}; merk=''; alku=0
    def korkeus(a,n,o):
        k=(n.upper(),n.islower(),o)
        if a: muu[k]=MER[a]
        p=60+PER[n.upper()]+12*n.islower()+12*(o.count("'")-o.count(','))
        if k not in muu and t==alku and n in 'Ff' and p in sido and p+1 not in sido: return p      # tahtiviivan yli sidottu f pitää palautusmerkkinsä
        return p+muu.get(k,1 if n in 'Ff' else 0)
    i=0
    while i<len(s):
        c=s[i]
        if c in ' ~.':
            merk+={'~':'aksentti ','.':'stacc '}.get(c,''); i+=1; continue
        if c in '|]:':
            while i<len(s) and s[i] in '|]:': i+=1
            if t>alku: PIT.setdefault(b,set()).add(round(t-alku,3)); b+=1; alku=t; muu={}
            continue
        m=re.compile(r'\[((?:'+NU+KE+r'-?)+)\]'+KE+'(-?)').match(s,i)
        if m: P=[(korkeus(*x[:3]),kesto(*x[3:])*2) for x in re.findall(NU+KE,m[1])]; d=kesto(*m.groups()[-4:-1]); P=[(p,d*k) for p,k in P]; tie=m.groups()[-1]
        else:
            m=re.compile(NU+KE+'(-?)').match(s,i)
            if m: P=[(korkeus(*m.groups()[:3]),kesto(*m.groups()[3:6]))]; tie=m[7]
            else:
                m=re.compile('[zx]'+KE).match(s,i); assert m,(v,b,s[i:i+30]); P=[]; tie=''; d=kesto(*m.groups())
        if P: d=P[0][1]
        uusi={}
        for p,k in P:
            if p in sido: n=sido[p]; n[1]+=k
            else: n=[t,k,p+(5 if v=='1' else -7),merk.strip(),rooli(v,b),b]; N.append(n)
            if tie: uusi[p]=n
        sido=uusi; t+=d; merk=''; i=m.end()
print({v:len(s) for v,s in AANI.items()},'tahteja',max(PIT),'poikkeavat pituudet',{b:x for b,x in PIT.items() if x!={2.0}})
for n in N:                                                  # kirjoitusvirhe tahdeissa 5-6: toinen sävel on dis kuten muissa laitoksissa
    if n[4]==0 and n[5] in(5,6) and abs(n[0]%2-.25)<.01: n[2]-=2
N=[n for n in N if not(n[4]==2 and n[5]==76)]+[[n[0]-4]+n[1:5]+[76] for n in N if n[4]==2 and n[5]==78]   # tahdin 76 vasemmassa kädessä on kirjoitusvirheitä; sama kuin tahti 78
N.sort(key=lambda n:(n[0],n[4],n[2])); json.dump([[round(n[0],4),round(n[1],4)]+n[2:] for n in N],open(sys.argv[2],'w')); print(len(N),'nuottia')
