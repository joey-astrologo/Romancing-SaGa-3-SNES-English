"""Tournament bracket. The party leader is drawn at the center of team 15."""
from contextlib import closing
import sqlite3
import re
from struct import pack
from . import oxalis as base,prologue,checkpoint,teak_trade,shop_prompts,batch,latin,name_entry
from .remaster import check
r=base.r
ROOT=r.WORK/'bracket'
MODES=('draw','left','final','win')


def folder(cart,mode):
    return ROOT/r.sha(cart)[:8]/(mode+'-panel' if mode in ('draw','left') else mode)


def capture(cart,mode):
    path=folder(cart,mode)
    teak_trade.capture(path,cart,script='bracket.lua',extra={'RS_BRACKET':mode})


def labels(cart):
    check(r.sha(cart[0x3d5960:0x3d59e0])=='7ddb50624d829fdd04c3653610ca57142aafbef5ed199328d888c06c4fb5b134','Team source')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        rows=db.execute("""select slot,offset,raw,decoded,ja,en from slots join strings
            on slots.category=strings.category and slot+1=id where slots.category='teams' order by slot""").fetchall()
    check([i for i,*_ in rows]==list(range(16)),'Tournament team count')
    for i,pc,raw,decoded,ja,en in rows:
        check(pc==0x3d5960+i*8 and cart[pc:pc+8]==raw and decoded==ja and en and batch.width(en)<=128,
              'Team ID '+str(i))
    return [(ja,en) for _,_,_,_,ja,en in rows]


def runs(i,text):
    def width(s):
        return latin.compose(s,batch.FONT)[1]-2
    if i==15:
        check(text=='Team SaGa','Player team')
        return [(36-width('Team'),'Team'),(92,'SaGa')]
    return [((128-width(text))//2,text)]


def art(i,text):
    data=bytearray(256)
    for x,s in runs(i,text):
        run=shop_prompts.cell_data(s,8,x)
        for j,v in enumerate(run):
            data[j]|=v
    return bytes(data)


def layout(cart):
    owned=prologue.layout(prologue.base.read())
    reserved=[(pc&65535,(pc&65535)+len(data))for pc,data in owned.items()if pc>>16==0x59]
    reserved.extend([(0x6c00,0x6e00),(0x7588,0x7988)])
    free=checkpoint.mirror_gaps(r.rom_bytes(),cart,0x59,0x9880,0x98e0,reserved=reserved)
    parts={0x599880:name_entry.assemble('bracket')}
    check(len(parts[0x599880])<=64,'Bracket routine size')
    directory=bytearray()
    for i,(_,en)in enumerate(labels(cart)):
        addr=checkpoint.fit(free,256)
        parts[0x590000+addr]=art(i,en)
        directory.extend(pack('<H',addr))
    parts[0x5998c0]=bytes(directory)
    return parts


def formation(cart):
    from . import redwood_formation as f
    label=f.menu.formations(cart)[15]
    check(label=='Tournament' and cart[0x2e66e:0x2e672]==bytes.fromhex('2200705a')
          and cart[0x5a7000:0x5a7167]==name_entry.assemble('redwood_formations'),'Special formation reader')
    # Reuse the short list path. FF excludes the party-size heading.
    for image in (r.rom_bytes(),cart):
        for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..\x5a))',image,re.S):
            check(not 0xcd38<=int.from_bytes(m[1][:2],'little')<0xcea8,'Formation reference')
    # One fewer 14-pixel cell than the seven-cell preset.
    delay=1466+93
    return [(0x5a7496,bytes(10),pack('<HHHHBB',0xcd40,0,175,0,255,1)),
            (0x5a7696,bytes(10),pack('<HHHHH',delay,0,0,0,delay+2)),
            (0x5acd40,r.rom_bytes()[0x1acd40:0x1acea0],f.packet(label,88))]


def changes(cart):
    check(r.sha(cart)==base.SHA,'Bracket parent')
    old=bytes.fromhex('a90838e538c220')
    return formation(cart)+[(0x5caad,old,bytes.fromhex('228098594ccaca'))]+[
        (pc,cart[pc:pc+len(d)],d)for pc,d in layout(cart).items()]


def trial():
    parent=base.read()
    return checkpoint.compose(parent,base.SHA,changes(parent))


def gate(cart):
    from . import zweig_gate_run as u
    tape,shots=u.inputs('signup')
    u.c.capture(folder(cart,'gate'),cart,tape,shots,state=u.t.ROOT/'paired/base/walk/s29480.bin',
                ram=[30223])
