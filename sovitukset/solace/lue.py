import mido,glob
NM=['intro','A','B','A2','C','D']
def lue(f):
    m=mido.MidiFile(f); tb=m.ticks_per_beat; out=[]
    for tr in m.tracks:
        t=0; on={}
        for e in tr:
            t+=e.time
            if e.type=='note_on' and e.velocity>0: on.setdefault((e.channel,e.note),[]).append(t)
            elif e.type in('note_off','note_on') and on.get((e.channel,e.note)):
                a=on[(e.channel,e.note)].pop(0); out.append((a/tb,(t-a)/tb,e.note))
    return sorted(set(out))
def osat(d):
    fs=['kaikki.midi']+['kaikki-%d.midi'%i for i in range(1,12)]
    return {n:(lue(d+'/'+fs[2*i]),lue(d+'/'+fs[2*i+1])) for i,n in enumerate(NM)}
if __name__=='__main__':
    for n,(r,l) in osat('src').items(): print(n,'RH',len(r),'loppu %.2f'%max(a+d for a,d,_ in r),'LH',len(l),'loppu %.2f'%max(a+d for a,d,_ in l),'alku %.3f %.3f'%(r[0][0],l[0][0]),[(round(a,2),round(d,2),p) for a,d,p in r[:8]])
