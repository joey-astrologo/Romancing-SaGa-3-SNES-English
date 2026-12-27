"""Close the Phase 2 menu inventory on the verified Celandine cartridge."""
import json
from struct import pack_into
from . import batch, checkpoint, cinnamon_shop, latin, menu_detail_digits as digits
from . import menu_inventory, menu_leonid as leonid, sage_menu
from .remaster import check

base=digits.base
r=base.r
ROOT=r.WORK/'cyclamen'
SHA='fb0cbb1946d3a8a4f5d79f19ee3e00300fb4c01183af91230d35ec5afb50e83f'


def read():
    cart=(checkpoint.patch.latest.DEST/'RS3-English-Cyclamen-ExHiROM.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Cyclamen')
    return cart


def replay():
    for cart in (base.read(),digits.trial()):
        leonid.capture(cart)
        digits.capture(cart)
    digits.warehouse([base.read(),digits.trial()])


def folders(key):
    def folder(h):
        if key=='skills':
            return leonid.ROOT/h
        if key.startswith('list'):
            return digits.ROOT/h/key
        return digits.ROOT/'warehouse'/key/h
    return folder(base.SHA[:8]),folder(SHA[:8])


def states(key):
    a,b=folders(key)
    for d,h in zip((a,b),(base.SHA,SHA)):
        check((d/'sha256.txt').read_text().strip()==h,'Wrong fixture '+key)
    prev,now=map(r.read_trace,(a,b))
    warehouse=key in sage_menu.LENGTH
    start,end=(720,2010+105*sage_menu.LENGTH[key]) if warehouse else (
        (840,2790) if key=='skills' else (780,1980))
    def samples(trace):
        return [(f,v) for f,k,v in trace if k=='state']
    check(samples(prev)==samples(now) and [t for t,v in samples(now)]==list(range(start,end+1))
          and now[-1][:2]==(end,'done'),key+' menu state')
    if not warehouse:
        check(prev==now,key+' calls')
    names={p.name for p in a.glob('*.party')}
    check(names=={p.name for p in b.glob('*.party')} and names,key+' missing snapshots')
    for name in names:
        data=(b/name).read_bytes()
        check(len(data)==(1280 if warehouse else 4096) and data==(a/name).read_bytes(),key+' party')
    return now,dict(states=end-start+1,snapshots=len(names))


def skills():
    from PIL import Image,ImageChops
    trace,result=states('skills')
    check([v for t,k,v in trace if k=='draw']==['3008 0000 25D0','3012 0280 25D0',
          '301C 0500 25D0','3026 0000 2990'],'Missing innate skill')
    for frame in range(1260,1891,90):
        old,new=[Image.open(d/f'{frame}.png').convert('RGB') for d in folders('skills')]
        x1,y1,x2,y2=ImageChops.difference(old,new).getbbox()
        check(48<=x1<x2<=208 and 110<=y1<y2<=238,'Change outside skill names')
        for i,name in enumerate(leonid.NAMES):
            y0=110+32*i
            red={(x,y) for x in range(160) for y in range(32) if new.getpixel((48+x,y0+y))==(255,0,0)}
            check(red=={(x-1,2*y+j) for x,y in latin.compose(name,batch.FONT)[0] for j in (0,1)},name)
    return dict(result,names=leonid.NAMES,frames=8)


def lists(cart,key):
    a,b=folders(key)
    _,result=states(key)
    for t in (1140,1200,1320,1500):
        v=bytearray((a/f'{t}.vram').read_bytes())
        def draw(addr,cell,tile,value):
            v[addr:addr+128]=cinnamon_shop.glyphs(cart,value)
            if cell:
                for delta in (0,2):
                    pack_into('<HH',v,cell+32*delta,tile+delta,tile+delta+4)
        if key!='list8':
            item=16 if t==1200 else 8
            cell=None if key=='list7' and t==1500 else 0xb56c
            draw(0x3100 if key=='list0' else 0x7100,cell,0x2310,cart[0x3e0001+4*item]&127)
            if key=='list7':
                for i in range(8):
                    draw(0x75c0+128*i,0xb0fa+128*i,0x235c+8*i,12)
        check(len(v)==65536 and v==(b/f'{t}.vram').read_bytes(),f'{key} graphics at {t}')
    return dict(result,vram=4)


def warehouse(cart,key):
    trace,result=states(key)
    a,b=folders(key)
    check((a/'start.bin').read_bytes()==(b/'start.bin').read_bytes(),'Different Warehouse seed')
    calls=[(t,v.split()) for t,k,v in trace if k=='call']
    check([(t,v[0]) for t,v in calls if v[0] in ('C5A09E','C5A1CE')]==
          {'store':[(1159,'C5A09E')],'withdraw':[(1266,'C5A1CE')]}.get(key,[]),'Warehouse transfer')
    lines=[int(v[-2]) for t,v in calls if v[0]=='C5F4AF' and v[2] in ('3880','1880','3AE0','3BE0')]
    check(lines and min(lines)>=225 and max(lines)<=261,'Warehouse transfer timing')
    for t,k,v in trace:
        if k=='shot':
            sage_menu._transfer((b/'start.bin').read_bytes(),(b/f'{t}.party').read_bytes(),key,t)
    if key=='many':
        for t,values in ((1230,[15]),(1335,[14,6])):
            v=(b/f'{t}.vram').read_bytes()
            for start,nums in ((0x7100,values),(0x75c0,range(22,30))):
                for i,n in enumerate(nums):
                    pc=start+128*i
                    check(v[pc:pc+128]==cinnamon_shop.glyphs(cart,n),f'Warehouse {t} value {n}')
    return dict(result,uploads=len(lines),last_scanline=max(lines))


def evidence(cart):
    check(r.sha(cart)==SHA,'Wrong combined build')
    data={'skills':skills()}
    for key in ('list0','list7','list8'):
        data[key]=lists(cart,key)
    for key in ('many','shields','store','withdraw'):
        data[key]=warehouse(cart,key)
    return data


def publish():
    parent=base.read()
    cart=digits.trial()
    proof=checkpoint.verify(parent,base.SHA,leonid.changes(parent)+digits.changes(parent),cart,SHA)
    data=menu_inventory.inventory(cart)
    check(data['labels']['Skill names']==180,'Missing innate skills')
    data.update(cartridge=proof,fixtures=evidence(cart))
    ROOT.mkdir(exist_ok=True,parents=True)
    (ROOT/'verified.json').write_text(json.dumps(data,indent=2)+'\n')
    rom,ips=checkpoint.patch.export(r.rom_bytes(),cart,SHA,'Cyclamen')
    check(read()==cart and r.sha(ips.read_bytes())==proof['patch'],'Wrong published pair')
    pairs=[(title,*(d/f'{frame}.png' for d in folders(key))) for title,key,frame in (
        ('Leonid · equipped skills','skills',1260),('Inventory · weapon power','list0',1200),
        ('Warehouse · stack counts and weapon power','list7',1200),
        ('Warehouse · shield evasion','many',1230),('Warehouse · armor defenses','many',1335),
        ('Warehouse · after storing an item','store',1230),
        ('Warehouse · after retrieving an item','withdraw',1335))]
    links=[('Private ROM',rom),('Japanese v1.1 IPS',ips),('Evidence',ROOT/'verified.json'),
           ('Events, Formation and Equipment',base.ROOT/'index.html'),
           ('Initial menu inventory',menu_inventory.ROOT/'index.html')]
    page="""<p>Cyclamen finishes the identified field menus. The left side shows Celandine.
    The right side shows Cyclamen. Both include the 36 Events objectives, 21 Formation descriptions
    on Y and the red Full warning. Use the link above to compare those screens with Chamomile.</p>
    <p>Leonid’s four innate skills keep their costs and red lettering. This brings the skill and
    spell lists to 180 skills and 42 spells. All 145 native descriptions are covered, including
    84 that turn the page after two seconds. The other skills have no native help entry.</p>
    <p>Inventory and Warehouse use the ten-pixel spacing from the shop. Look at the right-hand
    quantities and the defense and evasion values below. The shop control matched in all four
    graphics snapshots.</p>
    <details><summary>What was checked</summary><p>Eight assisted Mesen comparisons cover Leonid,
    three full lists, two Warehouse previews and both transfer directions. All 13,763 menu states
    and 194 party snapshots match. Fixtures set up the party, items or menu in memory.
    Hardware and complete routes remain for the final testing phase. Battle commands, minigames
    and field dialogue are separate work.</p></details>"""
    (ROOT/'index.html').write_text(checkpoint.report(ROOT,'Cyclamen · Field menus',page,pairs,links,proof))
    return proof


if __name__=='__main__':
    print(publish())
