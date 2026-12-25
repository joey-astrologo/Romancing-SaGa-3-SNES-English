"""Marjoram. The chancellor at the door and the Knee Split victory notice."""
from struct import pack
from . import fennel as f, fennel_knee as knee, marjoram_chancellor as door, name_entry, yew
from .remaster import check

r,p=f.r,f.palace
ROOT=r.WORK/'marjoram'
START,END=0x53c0e0,0x53c300
SLOT=0x410000+5*0x400
MASK=0x67a600+(START-p.START)//8
PAGES={
    62342:(('Why, Chancellor, how','might I be of service?'),),
    62348:(("I've come to check on",'Lady Monika.','How is she?'),),
    62358:(('The lady appears to be','overly fatigued today,'),('and has just retired','to her quarters.')),
    62364:(('I see, I see. By all','means, let Lady Monika','rest until the'),
           ('morrow so that she may','regain her strength.')),
}


def event(image,*,pages=PAGES):
    records=door.passages(image)
    check(list(pages)==list(records),'Wrong chancellor passages')
    check(r.sha(image)==f.SHA and image[SLOT:SLOT+5]==bytes(5),'Expected Fennel and unassigned 400')
    for a,b in ((START,END),(0x67a400,0x67a450),(0x67a504,0x67a506),
                (0x67a592,0x67a59c),(0x67c690,0x67c750)):
        check(image[a:b]==r.rom_bytes()[a-0x400000:b-0x400000],'Wrong mirror')
    bounds=[]
    for k in range(3072):
        lo,bank,hi=p.a.event_direct.SLOT.unpack_from(image,0x410000+k*5)
        if bank:
            check(bank<<16|hi<START or bank<<16|lo>=END,'Occupied directory')
            if hi==0xc0d3:
                bounds.append(k)
    check(bounds==[0x842] and image[0x67a500:0x67a504]==bytes.fromhex('d3c08200')
          and image[0x67a205:0x67a209]==bytes.fromhex('cf00a567')
          and image[0x67a380:0x67a391]==bytes.fromhex('ad1bd5c94208d021ad20d5cf00a567d018'),
          'Different first-depth dispatch')
    check(image[MASK:MASK+(END-START)//8]==bytes((END-START)//8),'Changed marker tail')
    raw=bytearray()
    marks,waits,calls=[],[],[]
    def pc():
        return START+len(raw)
    def draw(block):
        marks.append(pc())
        raw.extend(block)
    cursor=door.LO
    for line,parts in pages.items():
        native=records[line]
        english=native['english'].replace('*NPCname $06','Monika').replace('*newline',' ')
        check([' '.join(words.split())for words in english.removesuffix('*pause').split('*pause')]==
              [' '.join(rows)for rows in parts],f'Steam mismatch {line}')
        raw.extend(image[cursor:native['start']])
        cursor=native['end']
        for j,rows in enumerate(parts):
            check(1<=len(rows)<=3,'Too many rows')
            for i,text in enumerate(rows):
                if i or j:
                    raw.append(0x24)
                check(p.a.batch.width(text)<=128,'Door too wide '+text)
                blocks=p.encode(text)
                if line==62348 and 'Monika' in text:
                    check(text=='Lady Monika.' and len(blocks)==5,'Unexpected name layout')
                    for v in blocks[:2]:
                        draw(v)
                    raw.extend(b'\x4a\x06')
                    calls.append(pc())
                    shape=p.a.name_window.default_masks(text,p.a.batch.FONT,5)[128:]
                    continue
                for v in blocks:
                    draw(v)
            waits.append(pc())
            raw.append(0x2c)
    raw.extend(image[cursor:door.END])
    check(pc()<END and len(calls)==1 and len(shape)==192 and len(waits)==6,'Unexpected scene bounds')
    bits=bytearray((END-START)//8)
    for pos in marks:
        i,k=divmod(pos-START,8)
        bits[i]|=1<<k
    call=pack('<HHH2s2s',calls[0]&65535,0xc690,0xd570,b'\xa4\x97',b'\x97\x87')
    code=name_entry.assemble('marjoram_door')
    check(len(code)<=80,'Door name reader overflow')
    # BIT tests the union of the two event IDs. All other matching IDs
    # still require the exact 842 end or the complete 400 guard.
    edits=[(SLOT,f.t.b.sinon.castle.slot_data(START,pc())),(START,bytes(raw)+bytes(1)),
           (0x67a206,b'\x04'),(0x67a504,pack('<H',pc()&65535)),(MASK,bytes(bits)),
           (0x67a383,bytes.fromhex('89bdf3')),(0x67a390,b'\x6f'),(0x67a400,code),
           (0x67a592,call),(0x67c690,shape)]
    return dict(events={0x400:(START,pc())},marks=marks,waits=waits,calls=calls,edits=edits)


def images():
    image=f.read()
    edits=event(image)['edits']
    scene=yew.join(image,image,edits)
    trial=yew.join(scene,image,knee.edits(image))
    check(yew.join(knee.apply(image),image,edits)==trial,'Overlapping Knee Split and Loanne')
    return dict(story=scene,test=trial)

FINAL=ROOT/'second'
SHA='9d2c6468cc2e8ceb2d633aa72675198c80d8b3634332bed4809942ea5cdfa70e'
DIGESTS=dict(test=SHA,story='b46bbefbafddd0fed24314df3321d68ebe8844c4d534c421907300019a73cadf')


def read(key='test'):
    image=(FINAL/(key+'.sfc')).read_bytes()
    check(r.sha(image)==DIGESTS[key],'Wrong Marjoram image')
    return image


def prepare():
    FINAL.mkdir(parents=True,exist_ok=True)
    for key,data in images().items():
        check(r.sha(data)==DIGESTS[key],'Changed Marjoram overlay')
        path=FINAL/(key+'.sfc')
        if not path.exists():
            with path.open('xb')as out:
                out.write(data)
        check(read(key)==data,'Existing image differs')


def scenes(base):
    info=f.scenes(base)
    new=event(f.read())
    check(info['events'].keys().isdisjoint(new['events']) and set(info['bits']).isdisjoint(new['marks']),
          'Door event collision')
    info['events'].update(new['events'])
    info['marks'].extend(new['marks'])
    info['bits']=sorted(info['bits']+new['marks'])
    check(len(info['events'])==70 and len(info['bits'])==4916,'Missing Marjoram events')
    return info


def record(job):
    image=read()
    if job=='route':
        f.t.k.run(FINAL/'route',image,mode='start',points=f.t.SHOTS)
    elif job=='formation':
        from . import sequoia_formations
        sequoia_formations.capture(FINAL/'formation',image)
    elif job=='guest':
        from . import sage_guest
        sage_guest.record(FINAL/'guest',image)
    elif job=='bedroom':
        from . import fennel_route
        fennel_route.record_trial(FINAL/'bedroom',image)
    elif job=='door':
        from . import marjoram_route
        marjoram_route.record()
    elif job=='hall':
        from . import marjoram_hall
        marjoram_hall.record()
    elif job=='palette':
        from . import marjoram_town
        marjoram_town.record()
    elif job=='knee':
        from . import marjoram_knee
        marjoram_knee.replay(marjoram_knee.JOINED,read('story'),image)
    elif job=='extra':
        door.story_map.record(FINAL/'extra',image)
    else:
        f.t.record_on(job,FINAL,image,SHA,'marjoram')


if __name__=='__main__':
    import sys
    from concurrent.futures import ProcessPoolExecutor,as_completed
    prepare()
    jobs=sys.argv[1:] or ('safety','campaign','spells','town','quest','route','probes','bedroom','formation','exits','guest','door','hall','palette','knee')
    with ProcessPoolExecutor(6)as pool:
        tasks={pool.submit(record,job):job for job in jobs}
        for result in as_completed(tasks):
            print(tasks[result],result.exception() or 'ok',flush=True)
        for result in tasks:
            result.result()
