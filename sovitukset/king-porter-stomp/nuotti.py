"""King Porter Stomp (Jelly Roll Morton), Melrosen pianonuotti 1925, tahti tahdilta.
Merkintä: kesto(8-osina):sävelet.  Etumerkit tulevat sävellajista; n # f = palautus, ylennys, alennus.
r = tauko, ~ = sidottu edelliseen, S.. = pisteellinen 8-osa + 16-osa -pari, T = trioli (1/4)."""
import re
P={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def av(s,key):
    m=re.fullmatch(r'([A-G])([n#f]?)(\d)',s); l,a,o=m.groups()
    d={'':-1 if l in key else 0,'n':0,'#':1,'f':-1}[a]
    return P[l]+d+12*(int(o)+1)
def bar(txt,key,okt=0):
    t=0.; ev=[]
    for w in txt.split():
        if w[0]=='S':       # S:a,b
            a,b=w[2:].split(','); it=[(1.5,a),(.5,b)]
        elif w[0]=='T': it=[(2/3,x) for x in w[2:].split(',')]
        else: d,x=w.split(':'); it=[(float(d),x)]
        for d,x in it:
            if x[0]=='~':
                b,dd,ns=ev[-1]; ev[-1]=(b,dd+d,ns)
            elif x!='r': ev.append((t,d,[av(n,key)+okt for n in x.split('.')]))
            t+=d
    assert abs(t-8)<1e-6,(txt,t)
    return [(a/2,b/2,c) for a,b,c in ev]          # iskuina
K4,K5='BEAD','BEADG'
R,L={},{}
def b(n,r,l,key,o=0,ol=None): R[n]=bar(r,key,o); L[n]=bar(l,key,o if ol is None else ol)
x="T:C5,D5,C5 S:Bn4,C5 1:G5.Dn5.G4 3:F5.Dn5.F4"; y="2:E3.A3.C4 2:r 4:Dn3.A3.Bn3"
b(1,x,y,K4,12); b(2,x,y,K4)
b(3,"S:G5.D5,B5 S:Gf5.D5,B5 S:F5.D5,B5 S:Ff5.D5,B5","2:E4.B4 2:En4.B4 2:F4.B4 2:F#4.B4",K4)
b(4,"2:D5.E5 2:r 2:E6.G5.D5 2:r","2:G4.B4 2:r 2:E2.B2.G3 2:r",K4)
A1=("2:E4.C4 1:E4.C4 1:F4 1:E4.C4 1:F4 2:E4.B3","2:A2.E3 2:A2.E3 2:A2.E3 2:Gf2.D3")
A2=("2:E4.An3 1:E4.An3 1:F4 1:E4.An3 1:F4 2:E4.An3","2:F2.C3 2:F2.C3 2:F2.C3 2:F2.C3")
A3=("1:r 1:B4 1:An4 1:B4 3:G5.D5 1:F5.D5","2:B1.B2 2:F3.B3.D4 2:B2.B3 2:F3.B3.D4")
A4=("1:An4 2:B4 1:G5.D5 1:~ 1:F5 1:D5 1:B4","2:D3.D4 2:F3.B3.D4 2:B2.B3 2:F3.B3.D4")
for s in(5,13):
    for i,q in enumerate((A1,A2,A3,A4)): b(s+i,*q,K4)
e="2:E2.E3 2:E3.G3.D4 2:B2.B3 2:E3.G3.D4"
b(9,"1:r 1:G4 1:F#4 1:G4 1:F5.D5.G4 3:E5.D5.G4",e,K4)
b(10,"1:F#4 3:G4 1:F5.D5.G4 3:E5.D5.G4",e,K4)
b(11,"1:r 1:C5 1:Bn4 1:C5 2:G5.E5.A4 2:F5.Dn5.A4","2:A2.A3 2:E3.A3.C4 2:C3.C4 2:Cf3.Cf4",K4)
b(12,"1:E5.G4 1:Dn5 1:Df5 1:An4 1:C5.D4 1:B4 1:G4 1:F4","1:B2.B3 1:r 2:r 4:r",K4)
b(17,"1:r 1:B4 1:An4 1:B4 3:G5.Bn4.G4 1:F5","2:D2.D3 2:A3.D4.F4 2:Dn2.Dn3 2:G3.Bn3.F4",K4)
b(18,"1:F5.C5 1:E5 1:C5 1:An4 2:D5.An4.F4 2:C5.An4.E4","2:A2.E3 2:E3.A3.C4 2:F2.F3 2:F2.F3",K4)
b(19,"1:C5.A4.Dn4 1:A4 1:B4 1:C5.A4.D4 1:~ 1:A4 2:B4.G4.D4","4:B2.F3 2:E2.E3 2:E2.E3",K4)
b(20,"2:A4.E4.C4 1:F5.C5.Gf4 1:E5 1:F5.D5.G4 1:E5.D5.G4 2:r","2:A2.E3 2:An2.An3 2:B2.B3 2:E2.E3",K4)
b(21,"2:A4.E4.C4 1:Dn5.Dn4 1:E5.E4 1:En5.En4 1:F5.F4 1:F#5.F#4 1:G5.G4","2:A2.E3 6:r",K4)
fm="2:F2.F3 2:F3.A3.C4 2:G2.G3 2:F2.F3"
b(22,"1:r 1:F5 1:A5.A4 1:C5 1:F5 1:A5.A4 2:~",fm,K4)
b(23,"1:r 1:En5 1:G5.G4 1:C5 1:En5 1:G5.G4 2:~","2:En2.En3 2:G3.B3.En4 2:C3.C4 2:B2.B3",K4)
# t. 24: bassossa painettu A ilman palautusta, vaikka sointu on F7 ja oikea käsi soittaa A-palautuksen -> luettu A-palautuksena
b(24,"1:r 1:C5 1:F5.F4 1:An4 1:C5 1:F5.F4 2:~","2:An2.An3 2:F3.An3.E4 2:F2.F3 2:F3.An3.E4",K4)
b(25,"1:r 1:D5 1:F5.F4 1:B4 1:D5 1:F5.F4 2:~","2:B2.B3 2:F3.B3.D4 2:B2.B3 2:Bn2.Bn3",K4)
b(26,"1:r 1:C5 1:A4 1:F5.C5.F4 1:~ 1:E5 1:C5 1:A4","2:C3.C4 2:E3.A3.C4 2:G2.G3 2:F2.F3",K4)
b(27,"1:r 1:G5.Dn5.B4 1:G5.Dn5.An4 1:G5.Dn5.Af4 2:~ 1:E5 1:F5","2:B2.B3 2:A3.B3.Dn4 2:F2.F3 2:A3.B3.Dn4",K4)
b(28,"1:E5.D5.G4 7:r","1:E2.E3 2:D2.D3 1:B1.B2 1:~ 1:B2 2:B2",K4)
b(29,"2:r 1:E5.E4 1:F5.F4 1:G5.G4 1:A5.A4 1:B5.B4 1:Bn5.Bn4","2:E2 6:r",K4)
b(30,"1:r 1:A5 1:C6.C5 1:F5 1:A5 1:C6.C5 2:~",fm,K4)
b(31,"1:r 1:G5 1:B5.B4 1:En5 1:G5 1:B5.B4 2:~","2:En2.En3 2:B3.C4.En4 2:C2.C3 2:B3.C4.En4",K4)
b(32,"1:r 1:F5 1:A5.A4 1:C5 1:F5 1:A5.A4 2:~","2:F2.F3 2:F3.A3.C4 2:F2.F3 2:E2.E3",K4)
b(33,"3:B5.F5.D5.B4 1:A5.A4 1:B5.B4 1:A5.A4 1:G5.G4 1:F5.F4","2:D2.D3 2:A3.D4.F4 2:Dn2.Dn3 2:F2.F3",K4)
b(34,"1:r 1:E5.C5.A4 1:F5 1:E5.C5.A4 1:~ 1:F5 2:E5.C5.A4","2:A2.A3 2:E3.A3.C4 2:A2.A3 2:E2.E3",K4)
b(35,"1:r 1:E5.D5.G4 1:F5 1:E5.D5.G4 1:~ 1:F5 2:E5.D5.G4","2:B2.B3 2:E3.G3.D4 2:B2.B3 2:E2.E3",K4)
b(36,"2:A5.C5.A4 6:r","2:A2.A3 1:F2.F3 1:E2.E3 2:E2.E3 2:C2.C3",K4)
b(37,"1:r 1:E5.G4 1:F5.Bn4.G4 1:Bn4 2:C5.A4 2:r","2:A1.A2 2:G2.Dn3.Bn3 2:A2.E3.C4 2:r",K4)
b(38,"1:A5.A4 1:G5.G4 1:A5.A4 1:B5.B4 1:C6.C5 1:G5.G4 1:A5.A4 1:B5.B4","1:A3.A2 1:G3.G2 1:A3.A2 1:B3.B2 1:C4.C3 1:G3.G2 1:A3.A2 1:B3.B2",K4)
b(39,"1:C6.C5 1:Bn5.Bn4 1:C6.C5 1:D6.D5 2:E6.E5 2:r","1:C4.C3 1:Bn3.Bn2 1:C4.C3 1:D4.D3 2:E4.E3 2:r",K4)
b(40,"2:A5.A4 1:G5.G4 1:Gf5.Gf4 1:~ 1:F5.F4 1:E5.E4 1:D5.D4","2:A3.A2 1:G3.G2 1:Gf3.Gf2 1:~ 1:F3.F2 1:E3.E2 1:D3.D2",K4,12)
b(41,"2:C5.C4 1:B4.B3 1:A4.A3 2:~ 2:A5.A4","2:C3.C2 1:B2.B1 1:A2.A1 2:~ 2:r",K4,12)
t1=("2:A5.D5.A4 2:G5.D5.G4 2:A5.D5.A4 2:G5.D5.G4","4:B2.B3 4:An2.An3")
t2=("1:En5.Gn4 2:F5.A4 1:D5.F4 2:~ 2:A5.D5.A4","2:A2.A3 2:A3.D4.F4 2:D3.D4 2:Cf3.Cf4")
t6=("1:En5.Gn4 2:F5.A4 1:B5.Dn5.A4 4:~","2:A2.A3 2:An2.An3 2:B2.B3 2:Af2.Af3")
for n in(42,44,46,50,52,54): b(n,*t1,K5)
for n in(43,45,51,53): b(n,*t2,K5)
for n in(47,55): b(n,*t6,K5)
b(48,"2:r 1:C5.Gn4.E4 1:B4 1:C5.Gn4.E4 1:E5 2:C5.Gn4.D4","2:Gn2.Gn3 2:r 2:E2.E3 2:r",K5)
b(49,"1:E5.Gn4.E4 2:C5.Gn4.D4 1:A4.Gf4.C4 2:~ 2:A5.D5.A4","2:B2.B3 2:E2.E3 2:A2.A3 2:Cf3.Cf4",K5)
s15=("1:r 1:En5 1:G5.D5.Gn4 1:En5 1:D5.Gf4 3:En5.C5.Gf4","2:Gn2.Gn3 2:E3.B3.D4 2:A2.A3 2:A2.A3")
b(56,*s15,K5); b(72,*s15,K5)
b(57,"2:D5.A4.F4 6:r","2:D3.D4 2:D2.D3 2:E2.E3 2:F2.F3",K5)
gl="2:G2.G3 2:G3.B3.D4 2:Gn2.Gn3 2:Gn3.B3.D4"
s1=("2:D5.B4.G4 2:r 2:D5.B4.En4 2:r",gl)
s2=("2:D5.A4.F4 1:r 1:D5.An4.F4 2:~ 2:D5.An4.F4","2:A2.A3 2:F3.Cf4.D4 2:D2.D3 2:F3.Cf4.D4")
s6=("2:D5.A4.F4 1:r 1:D5.A4.F4 2:~ 2:D5.A4.F4","2:A2.A3 2:r 2:B2.B3 2:A2.A3")
for n in(58,60,62,66,68,70): b(n,*s1,K5)
for n in(59,61,67,69): b(n,*s2,K5)
for n in(63,71): b(n,*s6,K5)
b(64,"2:r 1:C5.Gn4.D4 1:B4 1:C5.Gn4.E4 1:E5 2:C5.Gn4.D4","2:Gn2.Gn3 2:r 4:E2.E3",K5)
b(65,"1:E5.Gn4.E4 2:C5.Gn4.E4 1:A4.Gf4.C4 2:~ 2:A4.F4.Cf4","2:B2.B3 2:E2.E3 2:A2.A3 2:D2.D3",K5)
b(73,"2:D5.A4.F4 1:En6.En5 1:En6.En5 1:~ 1:D6.D5 2:E6.E5","2:D3.D4 2:D2.D3 2:E2.E3 2:F2.F3",K5)
dl="2:A2.A3 2:A3.Cf4.D4.F4 2:D2.D3 2:A3.Cf4.D4.F4"
for n in(74,76,78): b(n,"2:D6.D5 6:r",gl,K5)
for n in(75,77): b(n,"2:r 1:En6.En5 1:En6.En5 1:~ 1:D6.D5 2:E6.E5",dl,K5)
b(79,"1:En5 2:F5 1:B4 4:~",t6[1],K5)
b(80,"2:r 1:C5.Gn4.C4 1:B4 1:C5.Gn4.E4 1:E5 2:C5.Gn4.D4","2:Gn2.Gn3 2:r 4:E2.E3",K5)
b(81,"1:E5.Gn4.E4 2:C5.Gn4.E4 1:A4.Gf4.C4 2:~ 2:En6.En5","2:B2.B3 2:E2.E3 2:A2.A3 2:D2.D3",K5)
# t. 82: bassosta puuttuu painetusta G:n palautus -> lisätty (vrt. t. 74, 84)
for n in(82,84,86): b(n,"2:En6.En5 2:r S:D6.D5,E6.E5 S:D6.D5,E6.E5",gl,K5)
for n in(83,85): b(n,"2:D6.D5 2:r 2:r 2:En6.En5",dl,K5)
b(87,"1:En6.En5 1:D6.D5 1:E6.E5 1:D6.D5 2:~ 1:En6.En5 1:D6.D5",t6[1],K5)
b(88,"2:E6.E5 2:D6.D5 1:En6.En5 1:D6.D5 2:E6.E5","4:Gn2.Gn3 4:Gf2.Gf3",K5)
b(89,"2:D6.D5 1:En6.En5 1:D6.D5 2:E6.E5 2:D6.D5","2:F2.F3 2:B2.B3 2:An2.An3 2:Af2.Af3",K5)
b(90,"1:En6.En5 1:D6.D5 2:E6.E5 2:D6.D5 1:A5 1:B5","2:Gn2.Gn3 2:Gf2.Gf3 2:F2.F3 2:A2.A3",K5)
b(91,"6:E6.Cf6.F5 2:r","6:D2.D3 2:r",K5)
if __name__=='__main__':
    assert sorted(R)==sorted(L)==list(range(1,92)); print('91 tahtia, kestot täsmäävät')
    N='C Db D Eb E F Gb G Ab A Bb B'.split()
    for n in range(1,92):     # pystysoinnit iskuittain tarkistusta varten
        o=[]
        for q in range(4):
            s={p%12 for a,d,c in R[n]+L[n] if a<q+.45 and a+d>q for p in c}; o.append('-'.join(N[i] for i in sorted(s)))
        print(n,' | '.join(o))
