"""Count Leonid reports the Loanne victory after the party visits the cave."""
import re
import struct
from . import anise, name_entry
from .remaster import check

road=anise.road
a,r,t=road.a,road.r,road.t
ROOT=r.WORK/'anise-victory'
START=0x5335c0
BITMAP=0x5406b8
CODE=0x5e4200
ROWS=(('Word has just arrived that','Marquis Mikhail has won the day',"against Godwin's army."),
      ('If you depart within the hour,','you should arrive home within short','order, and the marquis will have','retaken Loanne.'))
TOKENS={k:road.castle.TOKENS[k] for k in ('Mikhail','Loanne')}
TOKENS['Godwin']=('[*NPCname $30]','4a30','cfd984b0ae')


def compile_event(image,delay=7,*,paired=False,basil=False):
    check(not basil or paired,'Basil requires the paired victory cue')
    check(r.sha(image)==anise.SHA,'Unexpected victory parent')
    source=t.source()
    speech=source[46106]+source[46119]
    for k,(word,op,raw) in TOKENS.items():
        check(speech.count(word)==1,'Missing '+word)
        speech=speech.replace(word,k)
        index=int(op[2:],16)
        at=0x3d1480+8*index if op.startswith('4a') else 0x3d1dc0+10*index
        check(image[at:at+len(raw)//2]==bytes.fromhex(raw),'Changed substitution')
    check(speech=='⏸\n'.join(' '.join(rows)for rows in ROWS)+'⏸','Different Steam words')
    original=r.rom_bytes()
    slot=road.g.f.TABLE+5*0x4e2
    lo,hi,digest=t.SCRIPTS[0x4e2]
    check(r.sha(image[lo:hi])==digest and image[lo:hi]==original[lo:hi],'Changed victory script')
    for index in range(3072):
        left,bank,right=a.event_direct.SLOT.unpack_from(image,road.g.f.TABLE+5*index)
        check(bank!=0x53 or right<(START&65535) or left>=(START&65535)+320,'Victory slot overlap')
    check(image[slot:slot+5]==bytes(5) and image[BITMAP:BITMAP+40]==bytes(40)
          and image[0x5ec044:0x5ec048]==bytes.fromhex('5c2a2154'),'Unexpected marker, event or reader')
    for lo,hi,digest in [(CODE,CODE+1280,'2a7fd2e3a5574141d38d504e19e2f4c298e92d3e57b21415d80f6f3d1967a91f'),
                         (START,START+320,'fc87f976de0d80bb745e1c39e338336ba98c0db020d826caf92c44a1dd77967a')]:
        check(r.sha(image[lo:hi])==digest and image[lo:hi]==original[lo-0x400000:hi-0x400000],
              'Occupied victory allocation')
        for raw in (image,original):
            for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..'+bytes([lo>>16])+rb'))',raw,re.S):
                check(not lo<=int.from_bytes(m[1],'little')<hi,'Reference into victory allocation')
    marks=[]
    data,table,art=bytearray(),bytearray(),bytearray()
    pauses=[]
    for index,page in enumerate(ROWS):
        for i,text in enumerate(page):
            if (index or i) and count<14:
                data.append(0x24)
            cells=road.castle.encode(text)
            count=len(cells)
            key=next((k for k in TOKENS if k in text),None)
            if key:
                _,op,raw=TOKENS[key]
                val=bytes.fromhex(raw)
                n=len(val)
                x=(a.batch.width(text.partition(key)[0]+'W')-a.batch.width('W'))//16
                pos=min(count-n,x)
                check(pos>=0,'Row too short for live name')
            for j,chunk in enumerate(cells):
                if key and pos<=j<pos+n:
                    if j==pos:
                        data.extend(bytes.fromhex(op))
                        table.extend(struct.pack('<HHH2s2s',(START+len(data))&65535,0x4300+len(art),
                                                 0xd56d+n,val[:2],val[-2:]))
                        art.extend(a.name_window.default_masks(text,a.batch.FONT,count)[64*pos:64*(pos+n)])
                else:
                    marks.append(START+len(data))
                    data.extend(chunk)
        if index==0:
            # Preserve the cue and the two original confirmation windows. The
            # combined welcome changes CPU alignment on this name dispatch.
            check(not paired or delay==7,'Unexpected combined cue timing')
            data.extend(bytes.fromhex('2b014e01504e0150' if basil else '2b02') if paired else bytes.fromhex('4e0150')*delay)
            data.extend(image[0x3b5069:0x3b5071])
        else:
            data.extend(bytes.fromhex('2b034e0150' if basil else '2b034e01504e0150' if paired else '2b012b014e0150'))
        pauses.append(START+len(data))
        data.append(0x2c)
    data.extend(image[0x3b50a4:0x3b50aa])
    limit=START+len(data)
    code=name_entry.assemble('anise_victory')
    check(limit<START+320 and len(art)==832 and len(table)==30 and len(code)<224,'Victory overflow')
    mask=bytearray(40)
    for pc in marks:
        k,b=divmod(pc-START,8)
        mask[k]|=1<<b
    edits=[(slot,road.castle.slot_data(START,limit)),(START,bytes(data)+b'\0'),(BITMAP,mask),
           (CODE,code),(CODE+224,struct.pack('<H',limit&65535)+table+art),
           (0x5ec044,bytes.fromhex('5c00425e'))]
    return dict(events={0x4e2:(START,limit)},marks=marks,edits=edits,pauses=pauses)


def build(image,delay=7):
    return anise.join(image,image,compile_event(image,delay)['edits'])
