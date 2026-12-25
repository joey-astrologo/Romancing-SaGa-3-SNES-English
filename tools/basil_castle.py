"""Leonid's other two responses when the cave lead is inactive."""
import ctypes
from pathlib import Path
import sys
from unittest.mock import patch
from . import saffron_trial as q
from .remaster import check

r,s=q.r,q.s
road,t,c=s.road,s.t,s.castle
a=road.a
ROOT=r.WORK/'basil-castle'
ENTRY=75176
SHOTS=(75350,75700)


def parent():
    return q.read(q.TIMED/'A','A')


def capture(folder,image,mode):
    road.g.h._capture(folder,image,r.sha(image),mode,module='tools.basil_castle')


def worker(digest,mode):
    if mode.startswith('arrow-'):
        frame,mode=mode[6:].split("-")
        shots=(int(frame),75700)
    else:
        shots=SHOTS
    lib=a.library()
    cart=Path.cwd()/'test.sfc'
    check(r.sha(cart.read_bytes())==digest,'Wrong test image')
    tape=road.readable(t.tape())
    state=(q.TIMED/'A/journey/s75176.bin').read_bytes()
    def press(frame,key):
        tick=ENTRY+frame-1
        if tick==ENTRY:
            check(lib.retro_unserialize(state,len(state)),'Bad initial state')
        ptr=lib.retro_get_memory_data(2)
        if tick==75259 and mode!='hint':
            flags=bytes.fromhex(mode)
            for offset,b in zip([0xf4aa,0xf4c1],flags):
                ctypes.memmove(ptr+offset,bytes([b]),1)
        mem=ctypes.string_at(ptr,0x20000)
        def value(at,size=2):
            return int.from_bytes(mem[at:at+size],'little')
        print(tick,f'{value(0xd51b):03X}',f'{value(0xd0a7):03X}',value(0xd9aa),value(0xd9ac),
              f'{value(0x78,3):06X}',f'{value(0x7b):04X}',mem[0x76],mem[0x77],value(0x914),
              value(0xf30a,4),value(0xf31a),r.sha(mem[0xf000:0xf500]),r.sha(mem),tape[tick],
              f'{value(0xd51d,3):06X}',f'{value(0xd520):04X}',mem[0xd56d:0xd577].hex(),
              mem[0xf4aa],mem[0xf4c1],file=log)
        return None if tape[tick]==255 else tape[tick]
    with open('field.tsv','w')as log,patch.object(t.core,'button',press),patch.dict(t.core.NATURAL,
            {'field-thomas':{i-ENTRY:f't{i}' for i in shots}}):
        t.core.run(r.CORES/'snes9x_libretro.dylib',cart,r.fills()['FF'],'field-thomas')


if __name__=='__main__':
    worker(*sys.argv[1:])


START,END=0x533480,0x5335b8
CODE,HOOK=0x5d5400,0x5d19b0
RANGES={START:(END,'1a63acbce14c8ecdddf52b7693163721fbbda598b00815ff384d89f27f0b4a4e'),
        CODE:(CODE+0x400,'b0836744141514cfe80ea4d2a03f751b7c7b43dbb9a07a8cb2cd184b7c2aea2f')}
INTRO=(0x3b4fbe,0x3b4fc8,'1dfae26b09d085b328cdd156cb74c374462fe3e02cfb875fc438799d9b0c55d7')
LINES={
    46063:('It will benefit no one for you to','spend your time worrying.', 'Enjoy yourselves.'),
    46071:('I am the Count of Podorui,','known widely as Count Leonid.'),
}


def source():
    import sqlite3,json
    from contextlib import closing
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        sf=a.sfc
        rev=sf.reverse({bytes.fromhex(k):v for k,v in db.execute('SELECT code,glyph FROM glyphs')})
        rows=list(db.execute('SELECT line,ja_cells,en FROM messages WHERE line IN (46063,46071) ORDER BY line'))
    check([line for line,_,_ in rows]==list(LINES),'Missing castle lines')
    original=r.rom_bytes()
    for (line,cells,en),(lo,hi) in zip(rows,[(0x3b4fb3,INTRO[0]),INTRO[:2]]):
        for name in ('Podorui','Leonid'):
            symbol,code,_=c.TOKENS[name]
            rev[symbol[1:-1]]=bytes.fromhex(code)
            en=en.replace(symbol,name)
        block=b''.join(sf.control(symbol) or rev[symbol] for symbol in sf.symbols(json.loads(cells)))
        check(block==original[lo:hi],'Changed Japanese source')
        check(en==(' '.join(LINES[line][:2])+'⏸\n'+LINES[line][2] if line==46063
                   else ' '.join(LINES[line])),'Changed Steam dialogue')
    return original


def event(image):
    import struct
    from . import name_entry
    original=source()
    with patch.dict(c.AREAS,RANGES),patch.dict(t.SCRIPTS,{0x4e0:INTRO}):
        slots=[c.guard(image,k,RANGES) for k in (0x4df,0x4e0)]
    bits=0x540000+(START&65535)//8
    bitmap=bytearray((END-START)//8)
    before=name_entry.assemble('saffron_pidona')[:128]
    split=name_entry.assemble('saffron_pidona',defines=['BASIL'])
    check(split[128:]==name_entry.assemble('saffron_pidona')[128:] and image[HOOK:HOOK+128]==before,
          'Wrong fallback guard')
    check(not any(image[bits:bits+len(bitmap)]) and image[0x5d1d30:0x5d1d32]==bytes.fromhex('8327'),
          'Occupied castle mask or wrong name fallback')
    # The five native conditional transfers remain in their original order.
    data=bytearray(original[t.SCRIPTS[0x4df][0]:0x3b4fb3])
    names,art,marks=bytearray(),bytearray(),[]
    def pc():
        return START+len(data)
    for line,rows in LINES.items():
        if line==46071:
            first_end=pc()
            data.append(0)
            second=pc()
        for i,row in enumerate(rows):
            if i:
                data.append(0x24)
            cells=c.encode(row)
            check(a.batch.width(row)<=208,'Wide castle line')
            if line==46071:
                name=('Podorui','Leonid')[i]
                _,op,raw=c.TOKENS[name]
                pos=len(cells)-6
                opcode=bytes.fromhex(op)
                val=bytes.fromhex(raw)
                offset=0x3d1480+8*opcode[1] if opcode[0]==0x4a else 0x3d1dc0+10*opcode[1]
                check(pos>=0 and image[offset:offset+6]==val+b'P','Unexpected native substitution')
                art.extend(a.name_window.default_masks(row,a.batch.FONT,len(cells))[pos*64:pos*64+320])
                end_cell=cells[-1]
                cells=cells[:pos]
            for block in cells:
                marks.append(pc())
                j,n=divmod(pc()-START,8)
                bitmap[j]|=1<<n
                data.extend(block)
            if line==46071:
                data.extend(opcode)
                marks.append(pc())
                j,n=divmod(pc()-START,8)
                bitmap[j]|=1<<n
                data.extend(end_cell)
                names.extend(struct.pack('<HH',(pc()-len(end_cell))&65535,0x5500+320*i)+val[:4]+val[-2:])
    limit=pc()
    code=name_entry.assemble('basil_castle')
    check(limit<END and len(art)==640 and len(names)==20 and len(code)<=208,'Castle data overflow')
    edits=[(slots[0],c.slot_data(START,first_end)),(slots[1],c.slot_data(second,limit)),
           (START,bytes(data)+b'\0'),(bits,bytes(bitmap)),(CODE,code),
           (CODE+208,struct.pack('<H',limit&65535)+names),(CODE+256,bytes(art)),(HOOK,split[:128])]
    return dict(events={0x4df:(START,first_end),0x4e0:(second,limit)},marks=marks,edits=edits)


def build():
    image=parent()
    return q.a.join(image,image,event(image)['edits'])


def hint(image,first='2b02',second='4e0150'):
    base=road.parent()
    old=s.events(base)[0]
    info=road.event(base,0x4e1,padding=(bytes.fromhex(first),bytes.fromhex(second)))
    result=bytearray(image)
    for pc,val in old['edits']:
        check(image[pc:pc+len(val)]==val,'Changed cave hint')
        result[pc:pc+len(val)]=base[pc:pc+len(val)]
    plain=bytes(result)
    return q.a.join(plain,plain,info['edits'])


def scenes():
    lead=road.event(road.parent(),0x4e1,padding=(bytes.fromhex('2b014e0150'),s.PADDING[1]))
    victory=s.victory.compile_event(q.a.read(),paired=True,basil=True)
    return [lead,s.events(road.parent())[1],victory,q.port.event(q.port.parent(),timed=True),event(parent())]


def timed():
    image=hint(build(),'2b014e0150')
    before=s.victory.compile_event(q.a.read(),paired=True)
    after=scenes()[2]
    check(len(before['marks'])==len(after['marks']) and before['pauses'][0]+6==after['pauses'][0],
          'Inconsistent victory timing')
    # Repack both holds and update the end guard. The name chain stays linked.
    changes=[]
    for i in (0,1,2,4):
        pc,old=before['edits'][i]
        addr,new=after['edits'][i]
        check(pc==addr and image[pc:pc+len(old)]==old,'Changed victory data')
        changes.append((pc,new+q.a.read()[pc+len(new):pc+len(old)]))
    return q.a.join(image,image,changes)


TIMED=ROOT/'timed'
SHA='3d9fac768aad9f6b70e94c80b983d000e110a1df20bb7d6d4738202182f412fc'
TRACE='be2d5450b287561a698acdbf0499a9b3b45f3b1f9c2df14b86d3abff61d14dfe'
CASES={
    '40':('4DF','aa1fa735d51bae1e70a588ff68311f38e5c79aa004ac93cee9ad7a6c032b10f1'),
    '4000':('4E0','0f39c562fd344f45857b0eb66256e089f0d88235066e721871110a6e76e75f28'),
    'hint':('4E1','c0cd851720835e30abf718154834fe71ad2e4583e5ab1a0796031c3a9756a7f5'),
    '50':('4E2','082c4ef25aa4a54e0531a5c0e81d0760621cf53e3a0172ebe02cfa82c5294b57'),
}


def control(mode):
    return ROOT/('control' if mode=='hint' else 'probe')/mode


def branches(folder,digest):
    check(r.sha((q.TIMED/'A/journey/s75176.bin').read_bytes())==
          '8ede6fd136a19baae75f16c9693fbac2a9c6648f40dba5a0cdbaa34c08c6ef7d','Wrong entry state')
    result={}
    for mode,(expected,trace) in CASES.items():
        old,new=control(mode),folder/mode
        check((old/'sha256.txt').read_text()==q.DIGESTS['A'] and
              (new/'sha256.txt').read_text()==digest and r.sha((old/'field.tsv').read_bytes())==trace,
              'Wrong assisted reference')
        left,right=[(d/'field.tsv').read_text().splitlines()for d in (old,new)]
        check(len(left)==len(right)==524,'Incomplete castle branch')
        calls=[]
        for k,(x,y) in enumerate(zip(left,right),ENTRY):
            a1,b=x.split(),y.split()
            check(len(b)==20 and a1[:5]+a1[7:8]+a1[9:13]+a1[14:15]+a1[18:]==
                  b[:5]+b[7:8]+b[9:13]+b[14:15]+b[18:],'Altered castle control or party')
            if k==75350:
                check(b[1]==expected and b[7]=='1','Wrong count reply')
            if mode in ('40','4000') and k>=75260:
                check(int(b[7])==int(k<75365),'Changed dismissal')
            if mode=='4000' and b[5]=='7ED56D':
                calls.append(b[15:18])
        if mode=='4000':
            check(calls==[['533530','3552','e3d9e5aa830000000000'],['533550','3552','ab8697e5d90000000000']],
                  'Unexpected name lookup')
        for tick in SHOTS:
            name=f't{tick}.png'
            if mode in ('40','4000') and tick==75350:
                lines=LINES[46063 if mode=='40' else 46071]
                for i,text in enumerate(lines):
                    c.check_row(new/name,text,87+16*i)
                from PIL import Image
                alt='arrow-75359-'+mode
                for base,sha,tracepath in ((ROOT/'original',q.DIGESTS['A'],old),(folder,digest,new)):
                    check((base/alt/'sha256.txt').read_text()==sha and
                          (base/alt/'field.tsv').read_bytes()==(tracepath/'field.tsv').read_bytes(),
                          'Unrelated arrow sample')
                left_file=ROOT/'original'/alt/'t75359.png'
                right_file=folder/alt/'t75359.png'
                for i,text in enumerate(lines):
                    c.check_row(right_file,text,87+16*i)
                with Image.open(left_file) as before,Image.open(right_file) as after:
                    check(before.size==after.size==(256,224),'Wrong Castle frames')
                    before,after=before.convert('RGB'),after.convert('RGB')
                    for y in range(224):
                        for x in range(256):
                            if not (16<=x<232 and 87<=y<87+16*len(lines)):
                                check(before.getpixel((x,y))==after.getpixel((x,y)),'Unrelated castle pixels')
            else:
                check((old/name).read_bytes()==(new/name).read_bytes(),'Wrong castle exit or sibling')
        result[expected]=len(right)
    return result
