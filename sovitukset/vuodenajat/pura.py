# Mutopian LilyPond-partituuri (4 vuodenaikaa) -> nuotit.json: osa -> stemma -> [aika, kesto, sävelet, merkit, tahti]. Ajat neljäsosina.
import sys,subprocess,json,re,os
from fractions import Fraction as F
import lilypond
SRC=sys.argv[1]; OSAT=[(s,n,w) for s in ('spring','summer','autumn','winter') for n,w in ((1,'One'),(2,'Two'),(3,'Three'))]
ST={'solo':'ViolinoPrincipale','v1':'ViolinoPrimo','v2':'ViolinoSecondo','va':'AltoViola','vc':'Violoncello'}
ENG=r'''\version "2.24.0"
#(define (nimi c) (ly:context-property c 'instrumentName "?"))
#(define (kirjoita c . x) (let ((m (ly:context-current-moment c)))
  (format #t "@ ~a ~a ~a ~a" (nimi c) (ly:moment-main m) (ly:moment-grace m) (ly:context-property c 'currentBarNumber 0))
  (for-each (lambda (y) (format #t " ~a" y)) x) (newline)))
#(define (Purku c) (make-engraver (listeners
  ((note-event e v) (kirjoita c "N" (+ 60 (* 2 (ly:pitch-tones (ly:event-property v 'pitch)))) (ly:moment-main (ly:event-property v 'length))
    (map (lambda (a) (cons (car (ly:event-property a 'class)) (ly:event-property a 'articulation-type '()))) (ly:event-property v 'articulations '()))))
  ((tie-event e v) (kirjoita c "T"))
  ((articulation-event e v) (kirjoita c "A" (ly:event-property v 'articulation-type)))
  ((tremolo-event e v) (kirjoita c "R" (ly:event-property v 'tremolo-type)))
  ((slur-event e v) (kirjoita c "S" (ly:event-property v 'span-direction))))))
'''
out={}
for s,n,w in OSAT:
    d=f'{SRC}/{s}/{s}-lys'; S=s.capitalize(); ly=ENG; st=''
    for x in ('','a','b','c','d'): ly+=re.sub(r'\\version "[^"]*"|#\(ly:set-option .old-relative\)|\\mark "."','',open(f'{d}/{s}{n}{x}.ly').read()).replace('-|','-!')+'\n'
    for k,v in ST.items(): st+=f'\\new Staff \\with {{ instrumentName = "{k}" \\consists #Purku }} \\{v}{S}{w}\n'
    ly+='\\score { << '+st+' >> \\layout { \\context { \\Score skipBars = ##f } } }\n'
    open('t.ly','w').write(ly)
    r=subprocess.run([str(lilypond.executable()),'-dbackend=null','-dno-print-pages','t.ly'],capture_output=True,text=True)
    err=[l for l in r.stderr.split('\n') if 'error' in l or 'barcheck' in l or 'bar check' in l]
    if err: print(s,n,err[:6])
    P={k:[] for k in ST}; tie=set(); art={}; gr={}
    for l in r.stdout.split('\n'):
        if not l.startswith('@ '): continue
        _,k,m,g,b,ty,*x=l.split(' ',6); t=F(m)*4; key=(k,t,F(g))
        if ty=='N':
            p,du,*_=x[0].split(' ',2); (P[k] if F(g)==0 else gr.setdefault((k,t),[])).append([t,F(du)*4,int(F(p)),int(b)])
        elif ty=='T': tie.add(key)
        elif ty=='A' : art.setdefault(key,set()).add(x[0].strip())
        elif ty=='R': art.setdefault(key,set()).add('R'+x[0].strip())
        elif ty=='S': art.setdefault(key,set()).add('(' if x[0].strip()=='-1' else ')')
    res={}
    for k,L in P.items():
        L.sort(key=lambda x:(x[0],x[2])); J=[]; last={}
        for t,du,p,b in L:
            q=last.get(p)
            if q and q[0]+q[1]==t and (k,q[5],F(0)) in tie: q[1]+=du; q[5]=t; continue
            q=[t,du,p,sorted(art.get((k,t,F(0)),())),b,t]; J.append(q); last[p]=q
        res[k]=[[float(q[0]),float(q[1]),q[2],q[3],q[4],[z[2] for z in gr.get((k,q[0]),[])]] for q in J]
    out[f'{s}{n}']=res; print(s,n,{k:(len(v),round(max(q[0]+q[1] for q in v),2),min(q[2] for q in v),max(q[2] for q in v)) for k,v in res.items() if v},'tahteja',max(q[4] for v in res.values() for q in v), sorted({a for v in res.values() for q in v for a in q[3]}))
json.dump(out,open('nuotit.json','w'))
