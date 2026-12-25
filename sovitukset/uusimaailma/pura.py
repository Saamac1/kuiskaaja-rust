# LilyPondin MIDI (yksi raita soittajaa kohti) ja tekstimerkinnät -> nuotit.json. Ajat neljäsosina.
#   python3 pura.py KANSIO nuotit.json
import sys,json,struct
from fractions import Fraction as F
def raidat(f):
    b=open(f,'rb').read(); tpq=struct.unpack('>H',b[12:14])[0]; i=14; out={}
    while i<len(b):
        n=struct.unpack('>I',b[i+4:i+8])[0]; d=b[i+8:i+8+n]; i+=8+n; j=0; t=0; st=0; nimi=''; auki={}; L=[]
        def vlq():
            nonlocal j; v=0
            while 1:
                c=d[j]; j+=1; v=v<<7|c&127
                if c<128: return v
        while j<len(d):
            t+=vlq()
            if d[j]==0xFF:
                ty=d[j+1]; j+=2; k=vlq(); x=d[j:j+k]; j+=k
                if ty==3: nimi=x.decode('utf8','replace')
                continue
            if d[j]>=0xF0: j+=1; k=vlq(); j+=k; continue
            if d[j]&128: st=d[j]; j+=1
            a=d[j]; j+=1
            if st&0xF0 in(0xC0,0xD0): continue
            v=d[j]; j+=1
            if st&0xF0==0x90 and v:
                L.append([t/tpq,0,a,v]); auki.setdefault(a,[]).append(L[-1])
            elif st&0xF0 in(0x80,0x90) and auki.get(a):
                q=auki[a].pop(0); q[1]=t/tpq-q[0]
        if L: out[nimi.rstrip(':')]=sorted(L)
    return out
R={}
for m in 'ALSF':
    T={}
    for r in open(f'{sys.argv[1]}/TXT_{m}.txt',encoding='utf8'):
        s,x,t=r.rstrip('\n').split('\t'); T.setdefault(s,[]).append((float(F(x)*4),t))
    N=raidat(f'{sys.argv[1]}/X_{m}.midi'); 
    for k,v in N.items():                                  # LilyPondin etuhelevirhe trion toisessa maalissa: viulut jäävät 13/128 iskua jälkeen
        if m=='S' and k in('v1','v2'): N[k]=sorted([t-13/128 if t>573 and abs((t-13/128)*8-round((t-13/128)*8))<1e-6 else t,d,p,x] for t,d,p,x in v)
    R[m]=dict(N=N,T=T)
    print(m,{k:(len(v),round(max(a+d for a,d,_,_ in v),1),min(n[2] for n in v),max(n[2] for n in v),min(n[3] for n in v),max(n[3] for n in v)) for k,v in N.items()})
json.dump(R,open(sys.argv[2],'w'))
