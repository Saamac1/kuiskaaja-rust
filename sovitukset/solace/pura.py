# Nuotti -> kaikki*.midi (osat ja kädet erikseen, kertaukset auki). Ajetaan nuottikansion kopiossa.
import glob,re,subprocess
import lilypond
OSAT=('intro','partOne','partTwo','partThree','partFour','partFive')
for f in glob.glob('*.ly'):
    t=open(f).read(); open(f,'w').write(re.sub(r'\\(csrh|cslh|ohs|ohh)\b','',t))      # vain ulkoasua
b='\\version "2.19.15"\n\\include "english.ly"\nbarRest = {\\skip 2 |}\nmyBreak = {}\nmyMark = {}\n'+''.join('\\include "%s.ly"\n'%n for n in OSAT)
for n in OSAT:
    for h in ('RH','LH'):
        b+='\\score { \\unfoldRepeats \\new Staff { \\time 2/4 \\%s%s } \\midi { \\tempo 4 = 60 \\context { \\Score midiChannelMapping = #\'voice } } }\n'%(n,h)
open('kaikki.ly','w').write(b)
subprocess.run([str(lilypond.executable()),'-s','-dno-print-pages','kaikki.ly'],check=True)
