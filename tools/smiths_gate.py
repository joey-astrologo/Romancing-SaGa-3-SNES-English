"""Fast selection of a completed item's Bold label in the Pidona workshop."""
import re,struct,tempfile,subprocess
from pathlib import Path
from . import checkpoint,event_direct
from .remaster import check

r=checkpoint.r
CODE,TABLE,GATE=0x6bce00,0x6bcf00,0x6b0f3d
HELPERS=(0x970,0x971,0x973,0x974,0x975,0x976)
h=bytes.fromhex


def assemble():
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        (p/'link').write_text('[objects]\nsmiths.o\n')
        subprocess.run(['wla-65816','-o','smiths.o',r.ROOT/'asm/smiths.asm'],cwd=p,check=True)
        subprocess.run(['wlalink','-b','link','gate.bin'],cwd=p,check=True)
        result=(p/'gate.bin').read_bytes()
        check(len(result)<256 and result.startswith(h('0848a57a'))and result.endswith(h('5c7a1cc0')),'Smith code')
        return result


def edits(cart,fields):
    limit=TABLE+24
    check(cart[GATE:GATE+4]==h('5c8c1cc0'),'Changed Taftan fallback')
    check(cart[CODE:limit]==cart[CODE-0x400000:limit-0x400000]==r.rom_bytes()[CODE-0x400000:limit-0x400000],
          'Workshop guard storage')
    for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..\x6b))',cart,re.S):
        check(not CODE-8<=int.from_bytes(m[1],'little')<limit+8,'Workshop code reference')
    for i in range(3072):
        lo,bank,hi=event_direct.SLOT.unpack_from(cart,0x410000+i*5)
        check(bank!=0x6b or hi<CODE%65536 or lo>=limit%65536,'Selector collision')
    slots={a:b for a,_,b in fields}
    table=bytearray()
    for i in HELPERS:
        lo,bank,hi=event_direct.SLOT.unpack(slots[0x410000+i*5])
        check(bank==0x46 and slots[0x460000+lo].startswith(h('4f5c45')),'Helper address')
        table.extend(struct.pack('<HH',lo+1,hi))
    return [(p,cart[p:p+len(b)],bytes(b))for p,b in ((GATE,h('5c00ce6b')),(CODE,assemble()),(TABLE,table))]


def targets(cart,i):
    from . import residents_check
    a,b=residents_check.bounds(cart,i)
    check(cart[a:a+2]==h('4f5c'),'Missing fast label')
    pos=a+2
    found={}
    while pos<b:
        op,var,item,skip,two,next_op,length=cart[pos:pos+7]
        check((op,var,skip,two,next_op)==(0x45,int(i<=0x971),0x4e,2,0x4e) and item not in found,'Item gate')
        pos+=7
        found[item]=pos
        check(length>1 and cart[pos+length-1]==0x2e and cart[pos]==0x50,'Item span')
        pos+=length
    check(pos==b,'Item limit')
    return a,b,found


def cases(cart):
    from . import hibiscus_gates_probe as old
    yield from zip(old.OLD,('C02095 53 6D20 6D7C 56','C02095 53 6464 6547 56','C02095 53 425B 4340 56',
                             'C02095 53 2800 2A6C 56','C02095 53 3400 3480 56','C02285 53 CA61 CC40 48'))
    for i in HELPERS:
        a,b,d=targets(cart,i)
        pc,limit=(a+1)&65535,b&65535
        for k in range(256):
            values=(k,255-k) if i<=0x971 else (255-k,k)
            yield (0x46,pc,limit,i,2,*values),f'C01C7A 46 {(d.get(k,b)-1)&65535:04X} {limit:04X} B8'
        for bank,cursor,end in [(x,pc,limit)for x in range(256)if x!=0x46]+[
                (0x46,pc+1,limit),(0x46,pc-1,limit),(0x46,pc,limit-1),(0x46,pc,limit+1)]:
            target='542206' if bank==0x53 else 'C01C8C'
            yield (bank,cursor,end,i,2),f'{target} {bank:02X} {cursor:04X} {end:04X} B8'


def proof(cart,*,capture=False):
    from . import hibiscus_gates_probe as old
    folder=r.WORK/'smiths'/r.sha(cart)[:8]/'probes'
    rows,results=zip(*cases(cart))
    if capture:
        old.probe(folder,cart,None,samples=rows)
    check((folder/'sha256.txt').read_text()==r.sha(cart),'Wrong smith probe image')
    check(tuple(tuple(map(int,s.split())) for s in (folder/'cases.txt').read_text().splitlines())==rows,'Probe inputs')
    actual=(folder/'paths.tsv').read_text().splitlines()
    check(len(actual)==len(results),'Probe count')
    for n,(got,want) in enumerate(zip(actual,results)):
        check(got==want,f'Label selection {rows[n]} {got} expected {want}')
    return len(rows)
