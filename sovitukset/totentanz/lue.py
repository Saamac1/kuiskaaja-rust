# Totentanzin MusicXML -> nuotit.json. Ajat neljäsosina, kertaukset avattuina.
#   python3 lue.py totentanz.mxl|.xml nuotit.json
import sys,json,zipfile,xml.etree.ElementTree as E
from fractions import Fraction as F
f=sys.argv[1]
if zipfile.is_zipfile(f):
    z=zipfile.ZipFile(f); f=z.open(next(n for n in z.namelist() if n.endswith('.xml') and 'META' not in n))
r=E.parse(f).getroot(); ID='picc fl ob cl fg cor tr tb1 tb2 tuba timp piatti tri tam piano v1 v2 va vc cb'.split()
S={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}; out={k:[] for k in ID}; raw={}; pit={}; TEMPO={}; REP={}
for k,p in zip(ID,r.findall('part')):
    div=1; tr=0; bars=[]
    for i,m in enumerate(p.findall('measure')):
        t=mx=last=F(0); N=[]; X=[]
        for e in m:
            if e.tag=='attributes':
                if e.find('divisions') is not None: div=int(e.findtext('divisions'))
                if e.find('transpose') is not None: tr=int(e.findtext('transpose/chromatic'))+12*int(e.findtext('transpose/octave-change') or 0)
            elif e.tag=='backup': t-=F(int(e.findtext('duration')),div)
            elif e.tag=='forward': t+=F(int(e.findtext('duration')),div); mx=max(mx,t)
            elif e.tag in('direction','sound'):
                o=t+F(int(e.findtext('offset') or 0),div)
                for s in e.iter('sound'):
                    if s.get('tempo'): TEMPO.setdefault((i,o),float(s.get('tempo')))
                for d in e.iter('dynamics'):
                    for q in d: X.append((o,'D',q.text or q.tag))
                for w in e.iter('wedge'): X.append((o,'W',w.get('type')))
                for w in e.iter('words'): X.append((o,'T',(w.text or '').strip()))
            elif e.tag=='barline':
                if e.find('repeat') is not None: REP.setdefault(e.find('repeat').get('direction'),set()).add(i)
                for g in e.findall('ending'):
                    REP.setdefault('end'+g.get('number'),set()).add(i)
            elif e.tag=='note':
                gr=e.find('grace') is not None; d=F(0) if gr else F(int(e.findtext('duration')),div); ch=e.find('chord') is not None
                a=last if ch else t
                if not ch: last=t; t+=d; mx=max(mx,t)
                q=e.find('pitch')
                if e.find('cue') is not None or (q is None and e.find('unpitched') is None): continue
                P=60 if q is None else S[q.findtext('step')]+int(q.findtext('alter') or 0)+12*(int(q.findtext('octave'))+1)+tr
                art=[x.tag for y in e.iter('articulations') for x in y]+[x.tag for y in e.iter('ornaments') for x in y if x.tag!='tremolo']
                for x in e.iter('tremolo'): art.append('R'+x.text.strip()+x.get('type','single'))
                for g in ('arpeggiate','fermata','glissando','slide'): art+= [g]*(e.find('.//'+g) is not None)
                sl=[x.get('type') for x in e.iter('slur')]; ti=[x.get('type') for x in e.findall('tie')]
                N.append(dict(t=a,d=d,p=P,a=art,s=sl,ti=ti,v=e.findtext('voice'),st=e.findtext('staff') or '1',g=gr,h=e.get('print-object')=='no'))
        bars.append((N,X)); pit[i]=max(pit.get(i,F(0)),mx)
    raw[k]=bars
nb=len(pit); jar=[]; i=0; alku=0; kerta=1                      # soittojärjestys
e1=REP.get('end1',set()); e2=REP.get('end2',set()); fw=REP.get('forward',set()); bw=REP.get('backward',set()); tehty=set()
while i<nb:
    if i in fw and i!=alku: alku=i; kerta=1
    if kerta==2 and i in e1 and i not in e2: i+=1; continue
    jar.append(i)
    if i in bw and i not in tehty: tehty.add(i); kerta=2; i=alku; continue
    if i in e2: kerta=1
    i+=1
nro=[m.get('number') for m in r.findall('part')[0].findall('measure')]; T=F(0); BAR=[]; TE=[]
XX={k:[] for k in ID}
for i in jar:
    BAR.append((float(T),nro[i],float(pit[i])))
    TE+=[(float(T+o),v) for (b,o),v in TEMPO.items() if b==i]
    for k in ID:
        N,X=raw[k][i]; XX[k]+=[(float(T+o),a,b) for o,a,b in X]
        for n in N: out[k].append([T+n['t'],n['d'],n['p'],n['a'],n['s'],n['ti'],int(n['v']),int(n['st']),n['g'],n['h']])
    T+=pit[i]
for k in ID:                                                 # sidekaaret yhteen, etuheleet erikseen
    L=[]; auki={}
    for n in sorted(out[k],key=lambda n:(n[0],not n[8])):
        q=auki.get(n[2])
        if 'stop' in n[5] and q and q[0]+q[1]==n[0] and not n[8]:
            q[1]+=n[1]; q[3]+=[a for a in n[3] if a not in q[3]]
            if 'start' not in n[5]: del auki[n[2]]
            continue
        n=n[:]; L.append(n)
        if 'start' in n[5]: auki[n[2]]=n
    out[k]=[[float(n[0]),float(n[1]),n[2],n[3],n[4],n[6],n[7],n[8],n[9]] for n in L]
json.dump(dict(N=out,X=XX,bar=BAR,tempo=sorted(TE)),open(sys.argv[2],'w'))
print('tahteja',nb,'->',len(jar),'iskuja',float(T),'kertaukset',{a:sorted(b) for a,b in REP.items()})
for k in ID:
    if out[k]: 
        c={}
        for n in out[k]:
            for a in n[3]: c[a]=c.get(a,0)+1
        print(k,len(out[k]),min(n[2] for n in out[k]),max(n[2] for n in out[k]),'etuh',sum(n[7] for n in out[k]),'piilo',sum(n[8] for n in out[k]),c)
