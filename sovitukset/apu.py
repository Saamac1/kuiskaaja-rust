# Yhteiset apurit: MIDI-kirjoitus ja kuorotiedosto. Kaikki ajat ovat sekunteja.
import random, struct
class Yhtye:
    def __init__(s, soittimet, siemen=1):                 # nimi: (GM-numero, voimakkuus, panorointi)
        s.r=random.Random(siemen); s.ev={}; s.ch={}
        for i,(n,(p,v,pan)) in enumerate(soittimet.items()):
            c=i if i<9 else i+1; assert c<16; s.ch[n]=c
            s.ev[n]=[(0,bytes((0xC0|c,p-1))),(0,bytes((0xB0|c,7,v))),(0,bytes((0xB0|c,10,pan)))]
    def n(s,w,t,d,p,v):
        a=max(0,int(t*1000)+s.r.randint(-4,4)); v=max(1,min(127,int(v)+s.r.randint(-4,4))); c=s.ch[w]
        s.ev[w]+=[(a,bytes((0x90|c,p,v))),(a+max(25,int(d*1000)),bytes((0x80|c,p,0)))]
    def kirjoita(s,f,loppu):
        def vlq(n):
            o=[n&127]; n>>=7
            while n: o.append(n&127|128); n>>=7
            return bytes(reversed(o))
        def trk(e):
            e=sorted(e,key=lambda e:(e[0],e[1][0]&0xF0==0x90)); o=b''; l=0
            for t,b in e: o+=vlq(t-l)+b; l=t
            return b'MTrk'+struct.pack('>I',len(o)+4)+o+b'\0\xff\x2f\0'
        k=next(iter(s.ev)); s.ev[k].append((int(loppu*1000),bytes((0xB0|s.ch[k],91,70))))
        open(f,'wb').write(b'MThd'+struct.pack('>IHHH',6,1,len(s.ev)+1,480)+trk([(0,b'\xff\x51\x03'+struct.pack('>I',480000)[1:])])+b''.join(trk(e) for e in s.ev.values()))
def kuoro(f,laulajat):                                    # (ääni,väylä,henkäys,nopeus,dB,pan,sentit,ms), [(alku,dB,[(tavu,sävel,kesto)])]
    with open(f,'w') as o:
        for v,L in laulajat:
            o.write('V\t'+'\t'.join(map(str,v))+'\n')
            for t,g,q in sorted(L,key=lambda x:x[0]): o.write('P\t%f\t%.1f\t'%(t,g)+'\t'.join('%s;%s;%f'%x for x in q)+'\n')
