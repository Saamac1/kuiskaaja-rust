# Hello Central! Give Me No Man's Land (Jean Schwartz, 1918), soitinversio popjazz-pankille.
# VM, CM: säkeistön ja kertosäkeen melodia, VERSE, CH: soinnut ja basso (sointu:iskut:basso) luettuna 1918 painoksesta
# (University of Illinois, James Edward Myers WWI Sheet Music Collection). Vastaäänet, jouset ja vispilät omia.
import random
import midi as demo
from midi import k
random.seed(18); R=random.uniform
S=demo.Song(100)
CL,FH,TS,PN,BS,ST,HM,VB=1,2,3,4,5,6,7,8
S.prog(CL,72,100,46); S.prog(FH,61,116,60); S.prog(TS,67,116,68); S.prog(PN,1,86,54); S.prog(BS,33,114); S.prog(ST,50,88); S.prog(HM,60,82,80); S.prog(VB,12,92,92); S.prog(10,41,124)
def tempo(beat,bpm): S.e.append((round(beat*480),-1,b'\xff\x51\x03'+int(6e7/bpm).to_bytes(3,'big')))
PC={'C':[0,4,7],'C6':[0,4,7,9],'C7':[0,4,7,10],'B7':[11,3,6,9],'A9':[9,1,4,7,11],'Adim':[9,0,3,6],'G7':[7,11,2,5],'G9':[7,11,2,5,9],'E7b9':[4,8,11,2,5],'E7':[4,8,11,2],
'Am':[9,0,4],'D7':[2,6,9,0],'D9':[2,6,9,0,4],'A7':[9,1,4,7],'G':[7,11,2],'Dm6':[2,5,9,11],'F7':[5,9,0,3],'Dm':[2,5,9],'Bb7':[10,2,5,8],'C9':[0,4,7,10,2],'F':[5,9,0],'F6':[5,9,0,2],
'Em':[4,7,11],'Eb7':[3,7,10,1],'G#dim':[8,11,2,5],'FM':[5,9,0,3]}
# sointu:kesto:basso  (painetun nuotin mukaan)
VERSE='''C:4:C|Am:2:A Adim:2:F|E7:1:E Am:3:-|Am:4:A|Am:4:A|D7:4:A|D7:4:A|G9:4:D|G9:4:D|C6:4:C|C6:1:C Am:3:-|Am:4:A|Am:2:A C7:2:C|Em:4:B|Em:2:E Adim:1:D# Eb7:1:D#|G:2:D Em:1:E G#dim:1:G#|D7:4:A|G7:4:G|G7:4:G'''
CH='''C:4:C|C:4:C|B7:4:F#|B7:2:F# A9:1:E Adim:1:D#|G9:4:D|G7:4:D|E7b9:4:B|E7:4:B|Am:4:A|D7:1.5:C A7:2.5:C#|G:4:D|Dm6:1.5:F E7:2.5:E|Adim:2:A Am:1:E F7:1:D#|D7:4:D|G7:2:G Dm:1:A Bb7:1:A#|G7:1.5:B D9:1.5:D G7:1:G|C:4:C|C:4:C|B7:4:F#|B7:2:F# A9:1:E Adim:1:D#|G9:4:D|G7:4:D|C9:4:G|C7:4:C|F:4:F|F6:4:F|C:4:E|C:2:C A7:2:A|Dm:1:F A7:1:E Dm:2:D|D7:2:D Dm:1:D G7:1:G'''
VM=['1 .5 C 1.5 .5 D 2 .5 E 2.5 .5 D 3 1 C','0 4.9 E','1 .5 C 1.5 .5 D 2 .5 E 2.5 .5 D 3 1 C','0 4.9 E','1 .5 C 1.5 .5 D 2 .5 E 2.5 .5 D 3 1 C','0 4.9 A','1 .5 G 1.5 .5 A 2 .5 B 2.5 .5 A 3 1 G','0 4.9 A','1 .5 C 1.5 .5 D 2 .5 E 2.5 .5 D 3 1 C','0 4.9 E','1 .5 E 1.5 .5 F# 2 .5 G 2.5 .5 F# 3 1 E','0 4.9 G','1 1 G 2 1 A 3 1 A#','0 1 B 1 2 B 3 1 B','0 .5 C5 .5 1 D5 1.5 1 C5 2.5 .5 B 3 1 A','1 1 F 2 1 F 3 1 F','0 .5 F .5 1 G 1.5 1 F 2.5 .5 E 3 1 D']
CM=['0 1 C 1 1 D 2 1 C 3 1 D','0 1 E 1 1 G 2 1 A 3 1 G','0 4.9 B','1 1 A 2 1 B 3 1 F#','0 4.9 A','1 1 G 2 1 C# 3 1 D','0 4 F','0 3.8 E','1 1 E 2 1 D# 3 1 E','0 .5 F# .5 1 E 1.5 2.4 G','1 1 G 2 1 F# 3 1 G','0 .5 A .5 1 G 1.5 2.4 B','1 1 C5 2 1 C5 3 1 C5','0 .5 C5 .5 .5 D5 1 .5 C5 1.5 1.5 B 3 1 A','1 1 F 2 1 F 3 1 F','0 .5 F .5 .5 G 1 .5 F 1.5 1.5 E 3 1 D',
'0 1 C 1 1 D 2 1 C 3 1 D','0 1 E 1 1 G 2 1 A 3 1 G','0 4.9 B','1 1 A 2 1 B 3 1 F#','0 4.9 A','1 1 G 2 1 F# 3 1 G','0 4 D5','0 3.8 C5','.5 .5 C5 1 .5 D5 1.5 .5 C5 2 .5 D5 2.5 .5 C5 3 .5 D5 3.5 .5 C5','0 .5 D5 .5 1 C5 1.5 2.4 D','.5 .5 C5 1 .5 D5 1.5 .5 C5 2 .5 D5 2.5 .5 C5 3 .5 D5 3.5 .5 C5','0 .5 D5 .5 1 C5 1.5 2.4 E','0 1 D 1 1 E 2 1 F 3 1 A','0 .5 C5 .5 1 A 1.5 1.5 A 3 1 G']
def nn(t): return k(t if t[-1].isdigit() else t+'4')
intro='Dm:1:F A7:1:E Dm:2:D|D7:2:D Dm:1:D G7:1:G|C6:2:C C6:2:C'.split('|')
v=VERSE.split('|')[1:]; c=CH.split('|'); assert len(c)==30 and len(CM)==30 and len(VM)==17 and len(v)==18
tag=['C6:2:C F7:1:F F7:1:F','G7:4:G']
bars=intro+v+c+tag+c[16:]+['A7:4:A','Dm:4:D','G7:4:G','C6:4:C','C6:4:C']
I=len(intro); V0=I+1; C1=I+len(v); C2=C1+30+2; END=C2+14
B=lambda i:4*i
def mel(ch,i,m,vel,tr=0,leg=.97):
    t=m.split()
    for q in range(0,len(t),3):
        b,d=float(t[q]),float(t[q+1]); arc=6 if d>=2 else 0
        S.n(ch,B(i)+b+R(.0,.035),d*leg,nn(t[q+2])+tr,vel+arc+(4 if b in(0,2) else 0)+R(-4,4))
# johdanto: kertosäkeen loppu, klarinetti oktaavia ylempänä
mel(CL,0,CM[28],80,12); mel(CL,1,CM[29],84,12); mel(CL,2,'0 3.6 C5',78,12)
for j,m in enumerate(VM): mel(CL if j<8 else FH,V0+j,m,80 if j<8 else 86,12 if j<8 else 0)
for j,m in enumerate(CM): mel(FH if j<16 else TS,C1+j,m,90 if j<16 else 88)
mel(TS,C1+30,'0 4.6 C5',86)
mel(HM,C1+30,'2 .5 E5 2.5 .5 D5 3 1 C5',74); mel(HM,C1+31,'0 1 B4 1 1 A4 2 1.8 G4',72)
for j,m in enumerate(CM[16:30]):
    i=C2+j
    mel(FH if j<8 else TS,i,m,96)
    if j>=8 and j<12: mel(HM,i,m,58,12)              # sordiino kaukana oktaavia ylempänä
    if j>=12: mel(CL,i,m,72,12)
# loppu: viimeinen säe vielä kerran, hiljaa, sitten loppusointu
i=END; mel(FH,i,'0 3.9 C#5',80)
mel(HM,i+1,'0 1 D 1 1 E 2 1 F 3 1 A',84,12); mel(HM,i+2,'0 .5 C5 .5 1 A 1.5 1.5 A 3 1.2 G',80,12); mel(HM,i+3,'0 6 C5',74,12)
def voice(pcs,prev,lo=53,hi=67,n=3):
    import itertools
    best=None
    pool=[x for x in range(lo,hi) if x%12 in pcs]
    ess=pcs[1:] if len(pcs)>3 else pcs
    for s in itertools.combinations(pool,n):
        if len({x%12 for x in s})<n or min(b-a for a,b in zip(s,s[1:]))<2: continue
        cost=sum(abs(a-b) for a,b in zip(s,prev))+sum(3 for x in s if x%12 not in ess)-(0 if len(pcs)<4 else 2*any(x%12==pcs[3] for x in s))-2*any(x%12==pcs[1] for x in s)
        if best is None or cost<best[0]: best=(cost,s)
    return list(best[1])
NN={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
prev=[55,60,64]; clash=[]; last=len(bars)-1
mels=[(a,x[2]) for a in [0]for x in []]
for i,bar in enumerate(bars):
    b=0; verse=i<C1; bal=C1<=i; big=C2<=i<END
    for t in bar.split():
        n,d,bs=t.split(':'); d=float(d); pcs=PC[n]; vo=voice(pcs,prev); prev=vo; at=B(i)+b
        if i==last: b+=d; continue
        if bs!='-':
            r=NN[bs]+36; r-=12 if r>46 else 0; r=r if r>=28 else r+12
            if i==last-1: S.n(BS,at,7,r,88)
            elif d>=4:
                S.n(BS,at,1.9,r,96); root=pcs[0]+36; root-=12 if root>43 else 0
                f=(pcs[2]%12)+36; f-=12 if f>43 else 0
                S.n(BS,at+2,1.8,root if root!=r else (f if f>=28 else f+12),88)
            else: S.n(BS,at,d*.95,r,94)
        if i==last-1:
            for j,x in enumerate([48,55]+vo): S.n(PN,at+j*.1,7,x,58)
        elif verse and d>=4:                          # painetun säestyksen rytmi: 1 & 2 3 & 4
            for x in vo: S.n(PN,at,.9,x,58+R(-4,4))
            for bb,dd in((1,.45),(1.5,.45),(2,.8),(3,.45),(3.5,.45)):
                for x in vo: S.n(PN,at+bb+R(0,.015),dd,x,(52 if bb==int(bb) else 44)+R(-4,4))
        else:
            st=[x for x in range(int(d))] if d>=1 else [0]
            for bb in st:
                for j,x in enumerate(vo): S.n(PN,at+bb+R(0,.02)+j*.012,min(.92,d),x,(60 if bb%2==0 else 53)+(5 if big else 0)+R(-4,4))
            if d%1: 
                for x in vo: S.n(PN,at+int(d),.45,x,48)
        if (C1<=i<C1+30 or i>=C2) :                   # jouset
            dd=d*.99 if i<last-1 else 7.5
            sv=voice(pcs,[60,64,69],57,74); 
            for x in sv: S.n(ST,at,dd,x,(66 if i<C2 else 80 if i<END else 62))
        b+=d
# klarinetin ja vibrafonin vastaukset pitkien nuottien alla: soinnun sävelet
def fill(ch,i,seq,vel):
    for b,d,x in seq: S.n(ch,B(i)+b+R(0,.02),d,k(x),vel+R(-4,4))
fill(CL,C1+2,[(1.5,.5,'D#5'),(2,.5,'F#5'),(2.5,.5,'A5'),(3,1,'F#5')],62)
fill(CL,C1+4,[(1.5,.5,'D5'),(2,.5,'F5'),(2.5,.5,'B5'),(3,1,'F5')],62)
fill(CL,C1+6,[(2,.5,'B4'),(2.5,.5,'D5'),(3,1,'G#5')],60); fill(CL,C1+7,[(2,.5,'G#4'),(2.5,.5,'B4'),(3,1,'D5')],58)
for a in(18,): fill(VB,C1+a,[(1,2.5,'F#5'),(1.5,2.2,'A5'),(2,1.8,'B5')],64)
fill(VB,C1+20,[(1,2.5,'F5'),(1.5,2.2,'A5'),(2,1.8,'B5')],64); fill(VB,C1+22,[(1,2.5,'E5'),(1.5,2.2,'G5'),(2,1.8,'A#5')],64)
fill(CL,C2+2,[(1,.5,'D#5'),(1.5,.5,'F#5'),(2,.5,'A5'),(2.5,.5,'B5'),(3,1,'A5')],70)
fill(CL,C2+4,[(1,.5,'D5'),(1.5,.5,'F5'),(2,.5,'A5'),(2.5,.5,'B5'),(3,1,'G5')],70)
fill(CL,C2+6,[(1,.5,'E5'),(1.5,.5,'G5'),(2,.5,'A#5'),(2.5,.5,'D6'),(3,1,'A#5')],68)
fill(VB,last-1,[(1,6,'G5'),(1.75,5.5,'A5'),(2.5,5,'C6'),(3.5,4,'E6')],56)
# vispilät
for i in range(V0,last-1):
    b0=B(i)
    if i>=END+2: 
        S.n(10,b0,.1,40,70); continue
    q=8 if C2<=i<END else 0
    for b in(0,2): S.n(10,b0+b,.1,40,84+q); S.n(10,b0+b,.1,36,46+q)
    for b in(1,3): S.n(10,b0+b,.1,38,80+q+R(-5,5)); S.n(10,b0+b,.1,44,58)
    if i%2: S.n(10,b0+3+2/3,.1,38,48)
    if i in(C1-1,C1+15,C2-1): S.n(10,b0+2+2/3,.1,39,84); S.n(10,b0+3+1/3,.1,39,92)
S.n(10,B(last-1),.1,51,44)
# tempot
tempo(0,98); tempo(B(2),92); tempo(B(I),104); tempo(B(C1-1)+2,88); tempo(B(C1),82); tempo(B(C1+8),88); tempo(B(C1+12),86); tempo(B(C1+15)+1.5,72); tempo(B(C1+16),82)
tempo(B(C2),84); tempo(B(C2+8),88); tempo(B(C2+12),80); tempo(B(END),70); tempo(B(END+1),70); tempo(B(END+2)+1.5,58); tempo(B(END+3),62)
if __name__=='__main__': S.save('hello-central.mid')
