# Lukee MusicXML-partituurin (.mxl): laulustemmat sanoineen ja pianosäestyksen. Ajat neljäsosina.
import zipfile, xml.etree.ElementTree as E
ST=dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11)
def score(path):
    z=zipfile.ZipFile(path); n=[x for x in z.namelist() if x.endswith('xml') and 'META' not in x][0]; r=E.fromstring(z.read(n))
    names={p.get('id'):p.findtext('part-name') for p in r.iter('score-part')}; out={}
    for p in r.iter('part'):
        t0=0; div=1; L=[]; bars=[]
        for m in p.findall('measure'):
            t=t0; end=t0; last=t0; bars.append(t0)
            for e in m:
                if e.tag=='attributes' and e.findtext('divisions'): div=int(e.findtext('divisions'))
                elif e.tag=='backup': t-=int(e.findtext('duration'))/div
                elif e.tag=='forward': t+=int(e.findtext('duration'))/div
                elif e.tag=='note':
                    d=int(e.findtext('duration') or 0)/div; ch=e.find('chord') is not None
                    if ch: a=last
                    else: a=last=t; t+=d
                    q=e.find('pitch')
                    if q is not None and d and e.find('cue') is None:
                        no=e.find('notations'); ty={x.get('type') for x in e.findall('tie')}
                        tr=e.find('.//tremolo'); ly=[(l.get('number') or '1',l.findtext('syllabic') or 'single',l.findtext('text') or '') for l in e.findall('lyric')]
                        L.append(dict(t=a,d=d,p=ST[q.findtext('step').lower()]+int(float(q.findtext('alter') or 0))+12*(int(q.findtext('octave'))+1),v=e.findtext('voice') or '1',s=int(e.findtext('staff') or 1),
                          tie='stop' in ty,start='start' in ty,ly=ly,trem=(tr.get('type'),int(tr.text or 0)) if tr is not None else None,ch=ch,bar=len(bars)))
                end=max(end,t)
            t0=end
        J=[]                                       # sidotut nuotit yhteen
        for x in sorted(L,key=lambda x:x['t']):
            if x['tie']:
                k=[y for y in J if y['p']==x['p'] and y['start'] and abs(y['t']+y['d']-x['t'])<.02]
                if k: k[-1]['d']+=x['d']; k[-1]['start']=x['start']; continue
            J.append(x)
        out[names[p.get('id')]]=(J,bars+[t0])
    return out
if __name__=='__main__':
    import sys
    S=score(sys.argv[1]); N='C C# D Es E F F# G As A B H'.split()
    for k,(J,b) in S.items():
        print('==',k,len(b)-1,'tahtia; pituudet',sorted({round(y-x,2) for x,y in zip(b,b[1:])}))
        cur=0; o=''
        for x in J:
            if x['bar']!=cur: cur=x['bar']; o+='\n%d| '%cur
            o+='%s%d:%g%s%s%s '%(N[x['p']%12],x['p']//12-1,round(x['d'],3),'+' if x['ch'] else '','~' if x['trem'] else '','"'+'/'.join(l[2] for l in x['ly'])+'"' if x['ly'] else '')
        print(o[:int(sys.argv[2]) if k=='Piano' else 100000])
