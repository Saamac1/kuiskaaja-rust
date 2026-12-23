import mido,re
def tracks():
    m=mido.MidiFile('partituuri/score.midi'); o={}
    for t in m.tracks:
        if not t.name or 'Dies' in t.name: continue
        k=t.name.split(':')[0]; a=0; on={}; L=o.setdefault(k,[])
        for x in t:
            a+=x.time
            if x.type=='note_on' and x.velocity: on.setdefault(x.note,[]).append(a)
            elif x.type in('note_off','note_on') and on.get(x.note): s=on[x.note].pop(0); L.append((s/384,(a-s)/384,x.note))
        L.sort()
    return o
S={'c':0,'d':2,'e':4,'f':5,'g':7,'a':9,'b':11}
def part(name):
    "nuotit (alku, kesto, sävel, sidottu edelliseen) ja tavut"
    src=re.sub(r'%.*','',open(f'partituuri/{name}.ily').read())
    i=src.index(name+'Voice'); r0=re.search(r"\\relative c('+)",src[i:]); b=src[i+r0.end():]; b=b[b.index('4/4')+3:b.index('\n}')]
    b=re.sub(r'\\[a-z]+','',b).replace('R1 * 3','R1*3').replace('|',' ')
    ref=48+12*len(r0[1]); step=0; d=1.; t=0; o=[]; slur=False
    oct_=ref//12; pl=0
    for k in b.split():
        m=re.match(r"^([a-gRr])(es|is|s)?([',]*)(\d+)?(\.*)(?:\*(\d+))?(.*)$",k); assert m,k
        n,acc,o2,du,dot,mul,rest=m.groups()
        if du: d=4/int(du)*(1.5 if dot else 1)
        if n in 'rR': t+=d*int(mul or 1); continue
        i=S_I.index(n); df=i-pl
        if df>3: oct_-=1
        if df<-3: oct_+=1
        oct_+=o2.count("'")-o2.count(','); pl=i
        p=oct_*12+S[n]+({'es':-1,'is':1,'s':-1}.get(acc,0)); o.append((t,d,p,slur)); t+=d
        if '(' in rest: slur=True
        if ')' in rest: slur=False
    l=src[src.index('lyricmode')+9:]; l=l[l.index('{')+1:l.index('}')]
    w=[]; joined=False
    for x in re.sub(r'[:!.,]','',l).split():
        if x=='--': joined=True; continue
        w.append((('' if joined else ' ')+x.lower())); joined=False
    return o,w,t
S_I='cdefgab'
if __name__=='__main__':
    T=tracks()
    for n in ('soprano','alto','tenore','basso'):
        o,w,t=part(n); a=[(round(x,3),p) for x,_,p,_ in o]; b=[(round(x,3),p) for x,_,p in T[n]]
        print(n,'neljäsosia',t,'nuotteja',len(o),'tavuja',len(w),'laulettavia',sum(not s for *_,s in o),'sama kuin LilyPond:',sorted(a)==sorted(b))
    print({k:(len(v),max(x+y for x,y,_ in v)) for k,v in T.items()})
