# Sentraali, mistä numeron saan: kuiskattu esitys urkujen, basson ja vispilöiden päällä.
#   python3 sovitus.py        -> sentraali-urut.mid
#   python3 sovitus.py mix    -> sentraali-kuiskaus.f32 (44100 Hz, stereo); tarvitsee tausta.wav:n ja LAUSU-ohjelman
# Säestyksen taso on vakio: se ei vaimene kuiskauksen alla. Kuiskaukselle tekee tilaa kiinteä kuoppa 2 kHz:ssä.
import random,subprocess,os,sys,numpy as np,bisect
import jazz as A, midi as demo
from jazz import VM,CM,VERSE,CH,PC,voice,NN,nn
random.seed(31); R=random.uniform
S=demo.Song(100)
OM,OC,PN,BS,ST,VB,CL=1,2,3,4,5,6,7
S.prog(OM,18,70,74); S.prog(OC,17,62,46); S.prog(PN,1,84,56); S.prog(BS,33,108); S.prog(ST,50,74); S.prog(VB,12,92,90); S.prog(CL,72,88,40); S.prog(10,41,104)
v=VERSE.split('|')[1:]; c=CH.split('|')
c1=c+['C6:2:C F7:2:F','G7:4:G']; c2=c+['C6:2:C F7:2:F','C6:2:C A7:2:A','Dm:2:D G7:2:G','C6:4:C','C6:4:C']
intro=A.intro
bars=intro+v+c1+c2
V0=len(intro)+1; C1=len(intro)+len(v); C2=C1+32; L=len(bars)
B=lambda i:4*i
TM=[(0,92),(B(3),96),(B(C1-2)+2,84),(B(C1),86),(B(C1+15)+1.5,76),(B(C1+16),86),(B(C2),84),(B(C2+15)+1.5,74),(B(C2+16),82),(B(C2+27),72),(B(C2+28),66),(B(C2+32),58)]
for b,t in TM: S.e.append((round(b*480),-1,b'\xff\x51\x03'+int(6e7/t).to_bytes(3,'big')))
def sec(b):
    s=0
    for j,(a,t) in enumerate(TM):
        e=TM[j+1][0] if j+1<len(TM) else 1e9
        if b>a: s+=(min(b,e)-a)*60/t
    return s
def mel(ch,i,m,vel,tr=0):
    t=m.split()
    for q in range(0,len(t),3): S.n(ch,B(i)+float(t[q])+R(0,.03),float(t[q+1])*.96,nn(t[q+2])+tr,vel+R(-4,4))
mel(OM,0,CM[28],92,12); mel(OM,1,CM[29],92,12); mel(OM,2,'0 3.5 C5',88,12)
for j,m in enumerate(VM): mel(OM,V0+j,m,74,12)
for j,m in enumerate(CM): mel(OM,C1+j,m,76,12); mel(OM if j<16 else CL,C2+j,m,72 if j<16 else 78,12)
mel(OM,C1+30,'0 3.8 C5',74,12)
mel(CL,C2+30,'0 3.8 C5',70,12)
prev=[55,60,64]
for i,bar in enumerate(bars):
    b=0; ref=i>=C1; two=i>=C2; end=i>=L-2
    for t in bar.split():
        n,d,bs=t.split(':'); d=float(d); pcs=PC[n]; vo=voice(pcs,prev); prev=vo; at=B(i)+b
        if i==L-1: continue
        dd=7.6 if end else d
        for x in vo: S.n(OC,at,dd*.97,x,78)
        if bs!='-':
            r=NN[bs]+36; r-=12 if r>46 else 0; r=r if r>=28 else r+12
            root=pcs[0]+36; root-=12 if root>43 else 0; f=(pcs[2]%12)+36; f-=12 if f>43 else 0; f=f if f>=28 else f+12
            if d>=4 and not end: S.n(BS,at,1.9,r,94); S.n(BS,at+2,1.8,root if root!=r else f,82)
            else: S.n(BS,at,dd*.95,r,90)
        if ref and not end:                             # piano: jälki-iskut
            for bb in np.arange(0,d,1):
                if int(b+bb)%2==1:
                    for x in vo: S.n(PN,at+bb+R(0,.02),.55,x,56+R(-4,4))
        if two:
            for x in voice(pcs,[60,64,69],57,74): S.n(ST,at,dd*.98,x,62)
        b+=d
def fill(i,seq,vel=60):
    for b,x in seq: S.n(VB,B(i)+b,3,A.k(x),vel)
fill(0,[(0,'F5'),(2,'D6')]); fill(2,[(0,'G5'),(1,'C6'),(2,'E6')])
for q in(C1,C2): fill(q+30,[(1,'G5'),(1.5,'C6'),(2,'E6')]); fill(q+18,[(2,'A5'),(2.5,'B5'),(3,'D#6')]); fill(q+6,[(3,'B5'),(3.5,'G#5')])
fill(L-2,[(1,'G5'),(2,'C6'),(3,'E6'),(4,'G6')],54)
for i in range(C1,L-2):
    b0=B(i)
    for b in(0,2): S.n(10,b0+b,.1,40,68 if i<C2 else 80)
    if i>=C2:
        for b in(1,3): S.n(10,b0+b,.1,38,66+R(-4,4))
# ---- teksti: (tahti, isku, enimmäiskesto iskuina, teksti, puhe dB, kuiskaus dB)
P=[]
def ln(i,b,mx,txt,sp=0,wh=-7): P.append([B(i)+b,mx,txt,sp,wh])
a=V0
ln(a,1,6,'Ryömii varjot harmaat,'); ln(a+2,1,6,'uneen vaipunut maa.'); ln(a+4,1,6,'Pienet lapsen varpaat'); ln(a+6,1,6,'hiipii alakertaan.')
ln(a+8,1,6,'Ensin ympärilleen'); ln(a+10,1,6,'ääneti katselee.',-2,-4); ln(a+12,1,9,'Sitten lapsi tarttuu telefooniin,'); ln(a+15,1,6.7,'lapsen äänellä kuiskaa luuriin:',-3,-3)
for q,n in((C1,0),(C2,1)):
    s,w=((-1,-5),(-5,-1))[n]                            # 1. kerta puhuen, 2. kerta enemmän kuiskaten
    ln(q,0,3.6,'Sentraali,',s,w); ln(q+1,0,6,'mistä numeron saan?',s,w); ln(q+3,1,5,'Ei-kenenkään maan,',s,w); ln(q+5,1,6,'isille asiaa.',s,w)
    ln(q+8,1,6.5,'Äiti isin sinne nyt jääneen',s,w); ln(q+10,1,6.5,'kertoi iltarukouksen jälkeen.',s,w)
    ln(q+12,1,3.7,'Kun numero löytyy,',s,w); ln(q+13,1,3.7,'ettehän hälytä.',s,w); ln(q+14,1,6.7,'Äidin unta ei saa häiritä.',-9 if n==0 else -40,0)
    ln(q+16,0,8,'Minua alkaa pelottaa,',s,w); ln(q+19,1,6,'yksin odottaa.',s,w); ln(q+21,1,8,'Voitteko kiiruhtaa?',s+1,w)
    ln(q+24,.5,7,'Tahdon tietää, miksi äiti itkeä alkoi,',s,w); ln(q+26,.3,7.4,'kun "jos sijaltain en nousisi" lausuin.',-8,0)
    ln(q+28,0,3.6,'Sentraali,',s if n==0 else -8,w); ln(q+29,0,7,'mistä numeron saan?',s if n==0 else -40,w+1)
# melodia: sävel iskulla
notes=[]
for st,ms in((V0,VM),(C1,CM),(C2,CM)):
    for j,m in enumerate(ms):
        t=m.split(); notes+=[(B(st+j)+float(t[q]),nn(t[q+2])) for q in range(0,len(t),3)]
notes.sort(); nb=[x[0] for x in notes]
def pitch(b): return max(-3,min(5,.5*(notes[max(0,bisect.bisect_right(nb,b+.01)-1)][1]-64)))
os.makedirs('ln',exist_ok=True)
WF=[1.]*len(P)
def render(rates,lens):
    with open('rivit.txt','w') as f:
        for i,(b,mx,txt,_,_) in enumerate(P):
            ws=txt.split(' '); tot=sum(map(len,ws)); pos=0; o=[]
            T=lens[i]/ (sec(b+1)-sec(b))
            for j,wd in enumerate(ws):
                o.append((wd+(' ' if j<len(ws)-1 else ''))+'@%.2f'%pitch(b+T*pos/tot)); pos+=len(wd)
            for w in(0,1): f.write('%d_%d|%.3f|%d|%s\n'%(i,w,rates[i]*(WF[i] if w else 1),w,'~'.join(o)))
    subprocess.run([os.environ['LAUSU'],'rivit.txt','ln'],check=True)
    return [len(np.fromfile('ln/%d_0.f32'%i,'<f4'))/44100 for i in range(len(P))]
if __name__=='__main__' and len(sys.argv)<2: S.save('sentraali-urut.mid')
if __name__=='__main__' and len(sys.argv)>1:                 # miksaus: python3 sovitus.py mix
    rates=[.8]*len(P); lens=[2.]*len(P)
    for _ in range(4):
        lens=render(rates,lens)
        for i,(b,mx,*_r) in enumerate(P):
            want=(sec(b+mx)-sec(b))*.93; rates[i]=float(np.clip(rates[i]*lens[i]/want,.76,1.05))
    for _ in range(3):
        lens=render(rates,lens)
        for i in range(len(P)): WF[i]*=len(np.fromfile('ln/%d_1.f32'%i,'<f4'))/44100/lens[i]
    lens=render(rates,lens)
    for i,(b,mx,t,_,_) in enumerate(P):
        room=sec(b+mx)-sec(b); d=len(np.fromfile('ln/%d_1.f32'%i,'<f4'))/44100
        print('%5.1f s  %.2f/%.2f s (kuiskaus %.2f) nopeus %.2f %s%s'%(sec(b),lens[i],room,d,rates[i],t,'  <<< YLI' if lens[i]>room*1.02 else ''))
    print('jaksot',[round(sec(B(x))) for x in(V0,C1,C1+16,C2,C2+16,L-2)])
    # ---- miksaus
    from scipy.signal import butter,sosfilt
    fs=44100; d=np.frombuffer(open('tausta.wav','rb').read()[44:],'<i2').reshape(-1,2)/32768.; M=np.zeros((len(d)+fs,2)); M[:len(d)]=d
    from scipy.fft import rfft,irfft,rfftfreq
    from scipy.signal import fftconvolve
    g=lambda x:10**(x/20); W=np.zeros(len(M)); on=np.zeros(len(M),bool)
    for i,(b,mx,t,_,_) in enumerate(P):
        t0=int((sec(b)+.06)*fs); y=np.fromfile('ln/%d_1.f32'%i,'<f4')
        lv=-1.5 if ('sijaltain' in t or 'unta' in t) else 0
        W[t0:t0+len(y)]+=y*g(lv); on[t0:t0+len(y)]=1
    f=np.maximum(rfftfreq(len(M),1/fs),1)
    ev=1/np.sqrt(1+(130/f)**4)*10**((2.0*np.exp(-(np.log2(f/300)/.9)**2/2)+1.5*np.exp(-(np.log2(f/2200)/.8)**2/2)-4/(1+(6500/f)**4))/20)
    W=irfft(rfft(W)*ev,len(M))                          # lämpöä ja selkeyttä, s:t pehmeämmiksi
    n=int(.9*fs); rng=np.random.default_rng(4); ir=rng.standard_normal((n,2))*np.exp(-np.arange(n)/fs*8)[:,None]; ir[:int(.02*fs)]=0
    lp=butter(2,3000,'low',fs=fs,output='sos')
    w=np.stack([fftconvolve(W,sosfilt(lp,ir[:,c_]))[:len(W)] for c_ in(0,1)],1)
    V=W[:,None]+w*(.14*np.sqrt((W**2).mean()/(w**2).mean()))
    eq=10**(-5*np.exp(-(np.log2(f/2000)/1.1)**2/2)/20)  # kiinteä, ei liiku kuiskauksen mukana
    M=irfft(rfft(M,axis=0)*eq[:,None],len(M),axis=0)
    aw=lambda F:(12194**2*F**4)/((F**2+20.6**2)*np.sqrt((F**2+107.7**2)*(F**2+737.9**2))*(F**2+12194**2))*1.2589
    def lev(z,m): zz=irfft(rfft(z,axis=0)*aw(f)[:,None],len(z),axis=0); return 20*np.log10(np.sqrt((zz[m]**2).mean()))
    A=int(sec(B(C1))*fs); Z=int(sec(B(L-2))*fs); k=np.zeros(len(M),bool); k[A:Z]=1
    BG=M*g(.4); V=V*g(lev(BG,k)+7.5-lev(V,on))          # kuiskaus 7,5 dB säestyksen yli (A-painotettu)
    mix=V+BG; print('dB(A): kuiskaus %.1f, säestys sen alla %.1f, tauoissa %.1f, huippu %.2f'%(lev(V,on&k),lev(BG,on&k),lev(BG,~on&k),abs(mix).max()))
    for nm,a_,b_ in(('säkeistö',V0,C1),('kerto 1',C1,C2),('kerto 2',C2,L-2)):
        q=np.zeros(len(M),bool); q[int(sec(B(a_))*fs):int(sec(B(b_))*fs)]=1; print(nm,'ero %.1f dB'%(lev(V,on&q)-lev(BG,on&q)))
    (mix/abs(mix).max()*.84).astype('<f4').tofile('sentraali-kuiskaus.f32')
