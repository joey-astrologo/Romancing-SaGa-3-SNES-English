"""Follow the automatic holds through the next controller input for every assisted name."""
from pathlib import Path
from unittest.mock import patch
from . import magnolia as m
from .remaster import check

j=m.j
SETS=tuple(dict.fromkeys((*j.f.EDITS,*j.EDITS)))
STAMPS=(*j.stamps('B','B'),74000,74020)


def capture(root,image,edits=SETS,*,candidate=m.SHA):
    check(m.r.sha(image)==candidate,'Unknown audience')
    for slot,name in edits:
        j.t.capture(root/f'long/{slot}-{name}',image,candidate=candidate,checkpoint=root/'trial/address.bin',
                    slot=slot,name=name,module='tools.magnolia_names')


def read(root,slot,name,*,candidate=m.SHA):
    folder=root/f'long/{slot}-{name}'
    with patch.object(j.t,'STAMPS',STAMPS):
        rows,_=j.t.read(folder,candidate,assisted=True)
    return rows


if __name__=='__main__':
    import sys
    sha,checkpoint,slot,name=sys.argv[1:]
    from . import magnolia_guard as guard
    check(sha in (m.SHA,guard.SHA,guard.FINAL) and (int(slot),name) in SETS,'Unexpected longer replay')
    keys,shots,start=j.actions('B','B')
    shots.update({k:f'speech{i}'for i,k in enumerate(STAMPS)})
    with patch.object(j.t,'actions',return_value=(keys,shots,start)),patch.object(j.t,'STAMPS',STAMPS):
        j.t.worker(sha,Path(checkpoint),int(slot),name)


def holds(rows):
    expected={0x55545e:180,0x5554da:164,0x55557d:112,0x5555a6:76}
    starts={}
    for pc,width in expected.items():
        times=[int(row[0])for row in rows if int(row[5],16)==pc]
        check(times and times==list(range(times[0],times[0]+width)),f'Changed hold at {pc:06X}')
        starts[f'{pc:06X}']=times[0]
    check(list(starts.values())==sorted(starts.values()),'Out of order')
    waits=[int(row[0])for row in rows if row[5]=='555641']
    check(waits and waits==list(range(waits[0],74001)) and waits[0]<74000 and
          rows[-19][0]=='74001' and rows[-19][5]=='555642' and rows[-1][5]=='555655',
          'Missed the next advance')
    return dict(starts=starts,margin=74000-waits[0])


def verify(root,*,candidate=m.SHA):
    result={}
    for slot,name in SETS:
        d=root/f'long/{slot}-{name}'
        rows=read(root,slot,name,candidate=candidate)
        encoded=j.a.camp_widths.encoded(name).hex()
        check(all(v[1]=='B59' and v[13]==encoded for v in rows),'Changed identity')
        address=j.t.panels(d,slot,name)
        pair=j.f.panels(d,slot,name)
        julian=j.panels(d,name if slot==0 else 'Julian')
        result[d.name]=dict(**holds(rows),address=address,pair=pair,julian=julian)
    return result
