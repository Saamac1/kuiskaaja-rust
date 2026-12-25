# MIDI-kirjoitus: ajat iskuina, kanavat 1–16. k("C#4") -> nuottinumero.
import struct
def vl(n):
    o=[n&127]; n>>=7
    while n: o.insert(0,(n&127)|128); n>>=7
    return bytes(o)
class Song:
    def __init__(s,bpm): s.e=[]; s.bpm=bpm
    def cc(s,ch,c,v): s.e.append((0,0,bytes([0xB0|ch-1,c,v])))
    def prog(s,ch,p,vol=100,pan=64):
        s.e.append((0,0,bytes([0xC0|ch-1,p-1]))); s.cc(ch,7,vol); s.cc(ch,10,pan)
    def n(s,ch,b,d,k,v):
        a=max(0,round(b*480)); s.e.append((a,2,bytes([0x90|ch-1,k,max(1,min(127,int(v)))]))); s.e.append((max(a+20,round((b+d)*480)),1,bytes([0x80|ch-1,k,0])))
    def save(s,fn):
        o=b'\0\xff\x51\x03'+int(6e7/s.bpm).to_bytes(3,'big'); t=0
        for a,_,m in sorted(s.e): o+=vl(a-t)+m; t=a
        o+=b'\0\xff\x2f\0'
        open(fn,'wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,480)+b'MTrk'+struct.pack('>I',len(o))+o)
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def k(t):
    b=N[t[0]]+t.count('#')-t[1:].count('b'); return b+12*(int(t[-1])+1)
