# Mutopian LilyPond-partituuri (BWV 565) -> nuotit.json: [alku, kesto, sävel, merkit, viivasto (0 oikea, 1 vasen, 2 jalkio), tahti], ajat neljäsosina.
import sys,subprocess,re,json
from fractions import Fraction as F
import lilypond
ENG=r'''\version "2.24.0"
#(define (nimi c) (let ((i (ly:context-id c))) (if (string=? i "RH") "0" (if (string=? i "LH") "1" "2"))))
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
s=open(sys.argv[1]).read(); s=re.sub(r'\\version "[^"]*"','',s)
i=s.index('\\score {'); s=s[:i]; s=re.sub(r'\\header \{.*?\n\}','',s,flags=re.S)
s+='\\score { << \\staffChurchOrgan >> \\layout { \\context { \\Staff \\consists #Purku } } }\n'
open('t.ly','w').write(ENG+s)
r=subprocess.run([str(lilypond.executable()),'-dbackend=null','-dno-print-pages','t.ly'],capture_output=True,text=True)
print([l for l in r.stderr.split('\n') if 'error' in l or 'warning' in l][:12])
N=[]; tie=set(); art={}
for l in r.stdout.split('\n'):
    if not l.startswith('@ '): continue
    _,k,m,g,b,ty,*x=l.split(' ',6); t=F(m)*4; k=int(k)
    if ty=='N': p,du,*_=x[0].split(' ',2); N.append([t,F(du)*4,int(F(p)),k,int(b)])
    elif ty=='T': tie.add((k,t))
    elif ty=='A': art.setdefault((k,t),set()).add(x[0].strip())
N.sort(key=lambda n:(n[0],n[3],n[2])); J=[]; auki={}
for t,d,p,k,b in N:                                         # sidekaaret: sama sävel jatkuu, vaikka viivasto vaihtuisi
    q=auki.get(p)
    if q and q[0]+q[1]==t and q[6]: q[1]+=d; q[6]=(k,t) in tie; continue
    q=[t,d,p,sorted(art.get((k,t),())),k,b,(k,t) in tie]; J.append(q); auki[p]=q
json.dump([[float(q[0]),float(q[1])]+q[2:6] for q in J],open(sys.argv[2],'w'))
print(len(J),'nuottia',float(max(q[0]+q[1] for q in J)),'iskua',{k:(min(q[2] for q in J if q[4]==k),max(q[2] for q in J if q[4]==k),float(max(q[0]+q[1] for q in J if q[4]==k))) for k in(0,1,2)})
