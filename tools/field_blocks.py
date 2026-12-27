"""Compile Bold rows for the installed field readers."""
from . import batch,cartridge,cartridge_audit,event_direct
from .remaster import check


class Script:
    def __init__(self):
        self.data=bytearray()
        self.marks=[]

    def raw(self,data):
        self.data.extend(data)

    def row(self,text,width,*,cues=None):
        if cues is not None:
            check('@' not in text,'A timed row needs a fixed width')
        if '@' in text:
            from .larkspur_return import glyphs
            check(text.count('@')==1,'Only one live name per line')
            blocks=glyphs(text,width-1,'@')
            for block in blocks:
                self.marks.append(len(self.data))
                self.raw(block)
            return len(blocks)
        blocks=(batch.width(text)+15)//16
        # The Minstrel's full-screen window has 15 cells. Keep its
        # last cell empty so a paragraph never wraps on its own.
        if width==15:
            width=14
        expected=batch.pack(text,width)
        parts=list(cartridge.encode_blocks(text,blocks,batch.FONT,limit=width))
        check(b''.join(parts).hex()==expected['encoded'],'Field encoding')
        if cues is not None:
            check(all(0<i<blocks for i in cues),'Cue outside line')
        for i,block in enumerate(parts):
            if cues and i in cues:
                self.raw(cues[i])
            self.marks.append(len(self.data))
            self.raw(block)
        return blocks

    def rows(self,lines,width,height,*,menu=False):
        check(0<len(lines)<=height,'Field height')
        # width must be the actual window width. Only a full row advances
        # the interpreter automatically. An inset is not a narrower window.
        newline=False
        for line in lines:
            if newline:
                self.raw(b'\x24')
            if menu:
                self.raw(b'\x26')
            newline=not line or self.row(line,width)<width
        check(newline or len(lines)<height,'Full final row would scroll')


def primula_bits(cart,spans):
    return marker_edits(cart,spans,'4F')


def marker_edits(cart,spans,bank):
    """Emit one bit per script byte, splitting any write crossing the 75 midpoint."""
    from . import story_space
    check(bank in story_space.regions(cart) or bank in ('4D','4F','75'),'Unsupported marker layout')
    p={**story_space.regions(cart),'4D':cartridge_audit.quince,'4F':cartridge_audit.primula,'75':cartridge_audit.cosmos}[bank]
    tables=(p.LOW,p.HIGH) if bank=='75' else (p.TABLE,)
    size=(p.STOP-p.FIRST)//(8*len(tables))
    changes=[]
    limit=p.FIRST
    stock=cartridge_audit.r.rom_bytes()
    for a,b,marks in sorted(spans):
        check(limit<=a<b<p.STOP and not a%8,f'Invalid {bank} span')
        check(cart[a:b+1]==stock[a-0x400000:b+1-0x400000],f'{bank} in use')
        bits=bytearray((b+8-a)//8)
        for pc in marks:
            i,bit=divmod(pc-a,8)
            check(a<=pc<b and not bits[i]&(1<<bit),f'Bad {bank} marker')
            bits[i]|=1<<bit
        pos=(a-p.FIRST)//8
        while bits:
            table,index=divmod(pos,size)
            at=tables[table]+index
            part=bytes(bits[:size-index])
            check(cart[at:at+len(part)]==bytes(len(part)),f'{bank} marker in use')
            changes.append((at,part))
            pos+=len(part)
            bits=bits[len(part):]
        limit=(b+8)&~7
    return changes


def edits(cart,scripts,*,bank='73',replaces=None,survey=None):
    """Assign disjoint, bitmap-aligned spans. Preserve one terminator per event."""
    pool=cartridge_audit.pool
    from . import story_space
    if bank in story_space.REGIONS or bank in story_space.EXTRA:
        check(story_space.active(cart) and bank in story_space.regions(cart),'Missing story reader')
    else:
        check(bank in ('73','4D','4F','75'),'Unsupported field bank')
    replaces=replaces or {}
    check(replaces.keys()<=scripts.keys(),"Replacement outside this build")
    gaps=list((survey or cartridge_audit.survey(cart))[bank]['ranges'])
    packed=[]
    spans=[]
    for n,script in sorted(scripts.items(),key=lambda pair:(-len(pair[1].data),pair[0])):
        # Quince's 4D reader handles fixed Bold glyphs only. A live
        # template starts with FF after the marked command byte.
        if bank=='4D':
            check(all(script.data[at+1]!=255 for at in script.marks),
                  f'Live name cannot render in bank 4D at {n:03X}')
        size=(len(script.data)+8)&~7
        check(0<=n<3072 and script.marks,'Invalid field script')
        match=min(((b-a,a,b) for a,b in gaps if b-a>=size),default=None)
        check(match is not None,f'No room in {bank} for {n:03X}')
        _,start,stop=match
        gaps.remove((start,stop))
        gaps.append((start+size,stop))
        end=start+len(script.data)
        pos=0x410000+5*n
        check(cart[pos:pos+5]==replaces.get(n,bytes(5)),f'Existing selector {n:03X}')
        packed.extend([(pos,event_direct.SLOT.pack(start&65535,start>>16,end&65535)),
                       (start,bytes(script.data)+b'\0')])
        spans.append((start,end,[start+x for x in script.marks]))
    packed.extend(pool.map_many(cart,spans) if bank=='73' else marker_edits(cart,spans,bank))
    return [(a,cart[a:a+len(d)],d) for a,d in packed]
