"""Text and event checks for Thomas's first visit, including edited names."""
from . import firefly_run as u, foxglove_follow_check as prior, anemone_check as old
from .remaster import check

e,r,ROOT=u.e,u.r,u.ROOT
ORIGINS=((96,173),(16,87),(16,87),(96,79),(96,79),(32,63),*[(16,63)]*4,(96,79),(16,15),
         *[(56,127)]*3,(16,15),*[(16,127)]*3,*[(16,15)]*3,(32,71),*[(16,15)]*3,
         *[(56,127)]*3,*[(16,15)]*2,(32,63),(16,31))
RETAIN={12:[11],13:[11],14:[11],15:[14],19:[18],20:[18],21:[18],26:[25],27:[25],28:[27],
        29:[27,28],30:[27,28]}


def panels(info,name):
    if name=='stock':
        name=u.prev.v.cress.NAMES[3]
    parts=[]
    for k,((line,i,addr),(x,y))in enumerate(zip(info['pauses'],ORIGINS)):
        if k==28:
            y+=16
        parts.append((x,y,tuple(row.replace('@',name)for row in info['pages'][line][i])))
        if k==1:
            yield [(x,y,parts[-1][2][:2]+('My grandfather...',)),
                   *((x+block*16+1,y+32,('...',))for block in (6,7,8))]
        else:
            yield [parts[j]for j in [*RETAIN.get(k,[]),k]]


def verify(root,base,trial):
    info=e.event(e.n.read())
    check(len(info['pauses'])==len(ORIGINS)==33,'Missing speech')
    for name in u.NAMES:
        pair=[]
        for side,cart in [('base',base),('trial',trial)]:
            folder=root/name/side
            tape,shots=u.inputs(side=='trial')
            rows=old.kc.read(folder,r.sha(cart),tape,shots,u.START)
            check(rows[0][13]==r.sha((u.prev.EVIDENCE/f'w{u.START}.bin').read_bytes()),'Changed start')
            check(rows[146126-u.START][1]=='554' and rows[149950-u.START][7]=='0'and
                  rows[-1][2:5]==['011','256','240']and rows[-1][11]=='2620','Wrong destination')
            pair.append(rows)
        old.compare(pair)
        first=bytearray((root/'Luna/trial'/f'w{u.prev.SWITCH}.bin').read_bytes())
        if name!='Luna':
            encode=u.prev.staff.c.b.prior.assist.encoded
            check(first[0xf300:0xf308]==encode(3,'Luna'),'Wrong character')
            first[0xf300:0xf308]=encode(3,name)
        check((folder/f'w{u.prev.SWITCH}.bin').read_bytes()==first,'Unexpected name setup')
        for tick,entry,items in zip(shots,info['pauses'],panels(info,name)):
            pc=entry[2]
            check(all(int(rows[j-u.START][5],16)==pc for j in (tick,tick+12)),f'Wrong pause {name} {tick}')
            old.ink(folder,tick,items)
        for tick,control in zip(shots[-3:]+[len(tape)],u.inputs(False)[1][-3:]+[len(tape)]):
            check((folder/f't{tick}.png').read_bytes()==(folder.parent/f'base/t{control}.png').read_bytes(),
                  'Changed interruption')
    return dict(pairs=len(u.NAMES),frames=len(rows)*len(u.NAMES),panels=33*len(u.NAMES))
