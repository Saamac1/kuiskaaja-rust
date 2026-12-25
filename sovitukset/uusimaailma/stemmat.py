# Mutopian LilyPond-partituuri -> MIDI (raita soittajaa kohti) ja esitysmerkinnät (TXT_*.txt). Ajetaan partituurin kopion kansiossa: python3 stemmat.py
import re,subprocess,glob,lilypond
LP=lilypond.executable(); CL=LP.parent/'convert-ly'
for f in sorted(glob.glob('*.ily')): subprocess.run([str(CL),'-e',f],check=True,capture_output=True)
# vihjenuotit pois
s=open('header.ily').read(); i=s.index('% Shorthand for labeled cues'); j=s.index('% used in a second ending in the Scherzo')
open('header.ily','w').write(s[:i]+'''cueWhile = #(define-music-function (instrument name dir music) (string? string? ly:dir? ly:music?) music)
trCueWhile = #(define-music-function (instrument name dir mc music) (string? string? ly:dir? ly:pitch? ly:music?) music)
'''+s[j:])
# E-, Es- ja osa C-trumpeteista on lähteessä oktaavin liian matalalla
for m in 'ALSF':
    f=f'brass.notes{m}.ily'; P=re.split(r'(?m)^(?=[a-zA-Z]+ = )',open(f).read())
    open(f,'w').write(''.join(re.sub(r"\\transposition (e|ef|c)(?![a-z'])",r"\\transposition \1'",p) if p.startswith('trumpet') else p for p in P))
def osat(m):
    L=[('fl1','fluteI'),('fl2','fluteII'),('ob1','oboeI'),('ob2','oboeII'),('cl1','clarinetI'),('cl2','clarinetII'),('fg1','bassoonI'),('fg2','bassoonII')]
    L+=[('cor1','hornI'),('cor2','hornII'),('cor3','hornIII'),('cor4','hornIV'),('tr1','trumpetI'),('tr2','trumpetII')]
    if m!='S': L+=[('tb1','tromboneI'),('tb2','tromboneII'),('tb3','bassTrombone')]
    if m=='L': L+=[('tuba','tuba')]
    L+=[('timp','timpani')]+([('tri','triangle')] if m=='S' else [('piatti','cymbal')] if m=='F' else [])
    return L+[('v1','violinI'),('v2','violinII'),('va','viola'),('vc','cello'),('cb','bass')]
for m in 'ALSF':
    s='\\version "2.25.12"\n\\include "header.ily"\n'+''.join('\\include "%s.notes%s.ily"\n'%(x,m) for x in('woods','brass','strings','percussion'))
    s+=r'''
#(define port (open-file "TXT_%s.txt" "wl"))
#(define (kirj ctx s) (format port "~a\t~a\t~a\n" (ly:context-id (ly:context-find ctx 'Staff)) (ly:moment-main (ly:context-current-moment ctx)) s))
#(define (T_engraver ctx)
  (make-engraver
   (listeners
    ((text-script-event e ev)
     (let ((t (ly:event-property ev 'text)))
      (format port "~a\t~a\t~a\n" (ly:context-id (ly:context-find ctx 'Staff)) (ly:moment-main (ly:context-current-moment ctx)) (if (string? t) t (markup->string t)))))
    ((note-event e ev) (kirj ctx (format #f "NUOTTI ~a ~a ~a" (ly:duration-log (ly:event-property ev 'duration)) (ly:duration-dot-count (ly:event-property ev 'duration)) (if (ly:pitch? (ly:event-property ev 'pitch)) (ly:pitch-semitones (ly:event-property ev 'pitch)) 0))))
    ((tremolo-event e ev) (kirj ctx (format #f "TREM ~a" (ly:event-property ev 'tremolo-type))))
    ((slur-event e ev) (kirj ctx (format #f "KAARI ~a" (ly:event-property ev 'span-direction))))
    ((trill-span-event e ev) (kirj ctx (format #f "TRILLI ~a" (ly:event-property ev 'span-direction))))
    ((articulation-event e ev) (kirj ctx (format #f "MERKKI ~a" (ly:event-property ev 'articulation-type))))
    ((absolute-dynamic-event e ev) (kirj ctx (format #f "DYN ~a" (ly:event-property ev 'text))))
    ((crescendo-event e ev) (kirj ctx (format #f "CRESC ~a" (ly:event-property ev 'span-direction))))
    ((decrescendo-event e ev) (kirj ctx (format #f "DIM ~a" (ly:event-property ev 'span-direction))))
    )))
'''%m
    v=''.join('    \\new Staff = "%s" \\with { midiMinimumVolume = #0 midiMaximumVolume = #1 } \\%sm%s\n'%(a,b,m) for a,b in osat(m))
    s+='mus = \\keepWithTag #\'score \\killCues <<\n \\new Devnull \\conductorm%s\n%s>>\n'%(m,v)
    s+='\\score { \\unfoldRepeats #\'(tremolo percent) \\mus \\midi { } }\n\\score { \\mus \\layout { \\context { \\Voice \\consists #T_engraver } } }\n'
    open('X_%s.ly'%m,'w').write(s)
    subprocess.run([str(LP),'-dno-print-pages','-s','X_%s.ly'%m],check=True,stderr=subprocess.DEVNULL)
