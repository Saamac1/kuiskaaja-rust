# Solace, A Mexican Serenade (Scott Joplin, 1909) pienelle jazzyhtyeelle. Nuotit: Mutopia 2015/01/25-482 (CC0).
import os,random,sys,subprocess
import midi
from lue import osat
random.seed(1909); R=random.uniform
O=osat('src'); O['B']=tuple([(max(0,a-1/6),d,p) for a,d,p in x] for x in O['B'])
S=midi.Song(66)
FH,CL,VN,TS,PN,GT,BS,ST,VB,HM=1,2,3,4,5,6,7,8,9,11
for ch,p,v,pan in((FH,61,116,60),(CL,72,100,44),(VN,111,108,78),(TS,67,112,66),(PN,1,92,52),(GT,25,118,84),(BS,33,94,64),(ST,50,92,64),(VB,12,98,36),(HM,60,66,82)): S.prog(ch,p,v,pan)
S.prog(10,41,116)
LEN={'intro':8,'A':64,'B':64,'A2':32,'C':64,'D':64}
ALKU={}; t=0
for n in LEN: ALKU[n]=t; t+=LEN[n]
END=t
def tempo(b,bpm): S.e.append((round(b*480),-1,b'\xff\x51\x03'+int(6e7/bpm).to_bytes(3,'big')))
def jaa(x,yla):                              # (ylin/alin linja, muut): nuotti kuuluu linjaan, jos mikään soiva ei peitä sitä
    L,M=[],[]; s=1 if yla else -1
    for a,d,p in x:
        if any(b<=a+.02 and b+e>a+.03 and s*q>s*p for b,e,q in x): M.append((a,d,p))
        else: L.append((a,d,p))
    return L,M
def yhdista(L):                              # sidotut toistot erikseen; päällekkäiset linjan nuotit katkaistaan
    L=sorted(L); o=[]
    for i,(a,d,p) in enumerate(L):
        nx=min((b for b,_,_ in L[i+1:] if b>a+.02),default=1e9); o.append((a,min(d,nx-a),p))
    return o
def h(b): return R(-.006,.02)
def soita(ch,T,L,v,tr=0,leg=.99,kaari=8):
    for a,d,p in L:
        fr=(a%8)/8; vv=v+kaari*(1-abs(fr-.45)*2)+(3 if a%1<.01 else 0)+(3 if d>=.75 else 0)+R(-3,3)
        S.n(ch,T+a+h(a),max(.08,d*leg),p+tr,vv)
def valisoitto(x,a,b): return [n for n in x if a-.01<=n[0]<b-.01]
RAN={}
for n,(rh,lh) in O.items():
    m,i=jaa(rh,True); b,g=jaa(lh,False); RAN[n]=(yhdista(m),i,yhdista(b),g)
def basso(T,L,v):
    for a,d,p in L:
        q=p-12 if p>=47 else p
        while q<28: q+=12
        S.n(BS,T+a+h(a),d*.96,q,v+(6 if a%2<.01 else 0)+R(-4,4))
def tausta(T,n,a,b,pv,gv,bv,piano=True):
    m,i,bs,g=RAN[n]
    basso(T,valisoitto(bs,a,b),bv)
    for x,d,p in valisoitto(g,a,b): S.n(GT,T+x+h(x),d*1.1,p+(12 if p<45 else 0),gv+R(-5,5))
    if piano: 
        for x,d,p in valisoitto(i,a,b): S.n(PN,T+x+h(x),d,p,pv+R(-4,4))
def jouset(T,n,a,b,v):                       # pitkä sointu puolelta tahdilta: tahdin yleisimmät sävelet
    m,i,bs,g=RAN[n]; al=O[n][0]+O[n][1]; pr=[60,64,67]
    x=a
    while x<b-.01:
        w={}
        for s,d,p in al:
            ov=min(s+d,x+2)-max(s,x)
            if ov>.3: w[p%12]=w.get(p%12,0)+ov
        pc=sorted(w,key=lambda k:-w[k]); kv=[]
        for k in pc:
            if all((k-q)%12 not in(1,11) for q in kv): kv.append(k)
            if len(kv)==3: break
        no=[]
        for q in pr[:len(kv)]:
            c=min((c for c in range(54,75) if c%12 in kv and c%12 not in [z%12 for z in no]),key=lambda c:abs(c-q),default=None)
            if c is not None: no.append(c)
        for c in no: S.n(ST,T+x,1.98,c,v+R(-2,2))
        pr=(sorted(no)+[60,64,67])[:3]; x+=2
def rummut(T,a,b,v,taytto=()):
    x=a
    while x<b-.01:
        S.n(10,T+x,.1,40,v+8); S.n(10,T+x,.1,36,v-26)
        S.n(10,T+x+.75,.1,38,v-14+R(-4,4)); S.n(10,T+x+1,.1,38,v+R(-4,4)); S.n(10,T+x+1.5,.1,38,v-6+R(-4,4)); S.n(10,T+x+1,.1,44,v-22)
        if (x+2)%16<.01: S.n(10,T+x+1.75,.1,39,v+2)
        x+=2
# ---- johdanto: unisono, vasen käsi oktaavia alempana
T=0; soita(PN,T,RAN['intro'][0],70); soita(CL,T,RAN['intro'][0],62)
for a,d,p in O['intro'][1]: S.n(PN,a+h(a),d,p-(12 if p>=60 else 0),62)
basso(T,[(a,d,p-12) for a,d,p in valisoitto(RAN['intro'][2],6,8)],82)
# ---- A: flyygelitorvi, sitten klarinetti
T=ALKU['A']; soita(FH,T,valisoitto(RAN['A'][0],0,32),84); soita(CL,T,valisoitto(RAN['A'][0],32,64),82)
tausta(T,'A',0,32,50,64,88); tausta(T,'A',32,64,52,66,92); jouset(T,'A',32,64,50); rummut(T,32,64,62)
for a,d,p in valisoitto(RAN['A'][0],32,64):  # vibrafoni kaikuna pitkille sävelille
    if d>=.7 and p>=72: S.n(VB,T+a+.02,d+.4,p,52)
# ---- B: tenori, sitten viulu jousten päällä
T=ALKU['B']; soita(TS,T,valisoitto(RAN['B'][0],0,32),88,-12); soita(VN,T,valisoitto(RAN['B'][0],32,64),86)
tausta(T,'B',0,32,54,66,94); tausta(T,'B',32,64,54,68,96); jouset(T,'B',0,64,54); rummut(T,0,64,70)
soita(FH,T,valisoitto(RAN['B'][0],48,64),66,-12)
# ---- A palaa: flyygelitorvi, vibrafoni oktaavia ylempänä
T=ALKU['A2']; soita(FH,T,RAN['A2'][0],82); tausta(T,'A2',0,32,46,62,86); rummut(T,0,32,58)
soita(VB,T,valisoitto(RAN['A2'][0],16,32),46,12)
# ---- C (F-duuri): piano yksin kitaran ja basson kanssa, sitten sordiino ja jouset
T=ALKU['C']; soita(PN,T,valisoitto(RAN['C'][0],0,32),76); tausta(T,'C',0,32,56,58,80)
soita(HM,T,valisoitto(RAN['C'][0],32,64),86,12); tausta(T,'C',32,64,58,60,84); jouset(T,'C',32,64,52)
soita(PN,T,valisoitto(RAN['C'][0],32,64),50)
# ---- D: vibrafoni ja klarinetti, sitten koko yhtye
T=ALKU['D']; soita(CL,T,valisoitto(RAN['D'][0],0,32),76); soita(VB,T,valisoitto(RAN['D'][0],0,32),62)
tausta(T,'D',0,32,52,64,90); rummut(T,0,32,64)
soita(VN,T,valisoitto(RAN['D'][0],32,64),84); soita(FH,T,valisoitto(RAN['D'][0],32,64),86,-12)
tausta(T,'D',32,64,58,68,98); jouset(T,'D',32,62,60); rummut(T,32,62,74)
for j,k in enumerate((65,69,72,77,81)): S.n(VB,END-.5+j*.14,3.5-j*.14,k,52)
S.n(ST,END-.5,3,60,48); S.n(ST,END-.5,3,65,48); S.n(BS,END-.5,3,29,70); S.n(PN,END-.45,3,53,48); S.n(10,END-.5,.1,51,48)
# ---- tempo: "Very slow march time"; fermaatit C-osassa ja D:n puolivälissä
KYMR=[(0,62),(6,56),(8,66),(ALKU['B'],69),(ALKU['B']+60,64),(ALKU['A2'],65),(ALKU['A2']+29,56)]
C=ALKU['C']
for k in(0,32): KYMR+=[(C+k,60),(C+k+7,46),(C+k+7.5,26),(C+k+8,60),(C+k+15,46),(C+k+15.5,26),(C+k+16,60),(C+k+29,50),(C+k+31.5,24)]
D=ALKU['D']
for k in(0,32): KYMR+=[(D+k,68),(D+k+14.5,52),(D+k+15.5,30),(D+k+16,68)]
KYMR+=[(D+31.5,30),(D+32,68),(D+58,60),(D+60,52),(D+62,44)]
for b,t in sorted(dict(KYMR).items()): tempo(b,t)
S.save('solace.mid')
if __name__=='__main__':
    TT=sorted(dict(KYMR).items())
    def sek(b):
        s=0
        for j,(a,t) in enumerate(TT):
            e=TT[j+1][0] if j+1<len(TT) else 1e9
            if b>a: s+=(min(b,e)-a)*60/t
        return s
    for n,x in [('A flyygelitorvi',ALKU['A']),('A klarinetti',ALKU['A']+32),('B tenori',ALKU['B']),('B viulu',ALKU['B']+32),('A paluu',ALKU['A2']),('C piano',C),('C sordiino',C+32),('D vibrafoni+klarinetti',D),('D kaikki',D+32),('loppu',END)]: print(n,'%d:%02d'%divmod(int(sek(x)),60))
    for n in RAN: print(n,'melodia',len(RAN[n][0]),min(p for _,_,p in RAN[n][0]),max(p for _,_,p in RAN[n][0]),'basso',len(RAN[n][2]),min(p for *_,p in RAN[n][2]),max(p for *_,p in RAN[n][2]))
    T0=[x for x in S.e if x[2][0]==255]
    if len(sys.argv)>1:
      for ch in range(1,12):
        q=midi.Song(66); q.e=T0+[x for x in S.e if x[2][0]!=255 and x[2][0]&15==ch-1]
        if len(q.e)<len(T0)+5: continue
        q.save('/tmp/s.mid'); subprocess.run(['python3',os.environ['MIDISIDIOUS']+'/tools/render.py','/tmp/s.mid','-o','/tmp/s.wav','--bank','popjazz'],check=True,capture_output=True)
        o=subprocess.run('ffmpeg -hide_banner -i /tmp/s.wav -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr; print(ch,[l.split()[1] for l in o.splitlines() if l.strip().startswith('I:')][-1])
