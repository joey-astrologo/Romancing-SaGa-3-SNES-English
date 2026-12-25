"""Recover the complete F03 selector without moving the menu reader."""
import struct
from . import regression as r, rowan_columns as columns
from .remaster import check

ROOT=r.WORK/'sycamore-events'
JUNIPER='3614487cf55ff44a6c673fb4ab2b2f9fc9303bd0ca86d6efef356d6c853ef4bc'
TABLE=0x3dfd46
COLUMN=0x3dfdb5
END=TABLE+41*3
LAST=0x3dffe5
POINTERS={COLUMN:0x39e0af,LAST:0x38ff68}
DEST={COLUMN:0x3dfff0,LAST:0x3dffe2}


def edits(image):
    check(len(image) in (0x400000,0x800000),'Expected 4 or 8 MiB')
    check(r.sha(image[0x57a6a:0x57cbc])=='22f14944ecf569b4ee48129ce7b06a2163803f2f8ee59ffee5f090cf4092cd95'
          and r.sha(image[TABLE:COLUMN])=='ec49245f24b2c234f644cf074c0ca7e69e2c2bf1d2a6bed8011379272ae84a79',
          'Changed Events code or conditions')
    check(r.sha(image[COLUMN:COLUMN+14])=='217aabb369eb23576a515f0311be758759c627dae1b8b6869fd99f60d70c567e'
          and r.sha(image[LAST-14:0x3e0000])=='9b5479513a1c60bcf60307771cc186895d20e05f0d8ceb30a6598c2bcd73b270',
          'Changed technique columns or tail')
    before,refs=columns.decode(image)
    check(all(refs.get(p)=={pointer} for p,pointer in POINTERS.items()),'Unrecognized skill references')
    check(image[LAST-3:LAST]==image[LAST:LAST+3]==bytes(3),'Changed overlap')
    chunks=[(p,(DEST[old]+0xc00000).to_bytes(3,'little')) for old,p in POINTERS.items()]
    chunks.extend([(COLUMN,b'\xff'*14),(LAST,image[LAST+3:LAST+14]+image[COLUMN:COLUMN+14])])
    out=bytearray(image)
    for p,b in chunks:
        out[p:p+len(b)]=b
    check(columns.decode(bytes(out))[0]==before,'Changed skill dictionary')
    return sorted(chunks)


def verify_dictionary(base,image):
    """Check the two lists, every glyph mask and the original selector."""
    before,prior=columns.decode(base)
    after,refs=columns.decode(image)
    check(before==after and len(before)==456,'Changed skill masks or record dimensions')
    check(all(prior.get(p)=={k} and p not in refs and refs.get(DEST[p])=={k}
              for p,k in POINTERS.items()),'Incorrect column moves')
    check(not any(a<END and a+14>TABLE for a in refs),'A skill still uses the journal')
    check(image[TABLE:END]==r.rom_bytes()[TABLE:END],'Selector differs from Japanese')
    return dict(records=len(after),columns=len(refs),selector=END-TABLE)


def apply(image):
    out=bytearray(image)
    for p,b in edits(image):
        out[p:p+len(b)]=b
    checksum=sum(out)&65535
    for p in range(0xffdc,len(image),0x400000):
        struct.pack_into('<HH',out,p,checksum^65535,checksum)
    check(sum(out)&65535==checksum,'Bad ROM checksum')
    candidate=bytes(out)
    verify_dictionary(image,candidate)
    return candidate


def capture(folder,image,*,many=False):
    from . import creation_cedar
    creation_cedar.capture(folder,image,int(many),driver='sycamore_events.lua')


def replay(root,base):
    from concurrent.futures import ThreadPoolExecutor
    image=apply(base)
    root.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(capture,root/side,cart,many=side=='many') for side,cart in
              (('control',base),('trial',image),('many',image))]
        for job in jobs:
            job.result()


def select(image,flags):
    """Recreate C5:7B41 without assuming the four trailing FFs are unused."""
    check(len(flags)==128,'Need all 256 progress nibbles')
    out=bytearray()
    for addr in range(TABLE,END,3):
        key,interval,slot=image[addr:addr+3]
        value=(flags[key//2]>>(0 if key%2 else 4))&15
        if interval>>4<=value<=(interval&15):
            out+=bytes((slot,(interval&15)-value))
    return bytes(out)


def _check(folder,image,*,many=False,old=False):
    check((folder/'image.sha256').read_text().strip()==r.sha(image),'Wrong journal image')
    rows=r.read_trace(folder)
    end=9840 if many else 9160
    check((end,'done',str(end)) in rows,'Truncated journal')
    frames=[line for line in rows if line[0]<=end]
    inputs=(folder/'input.bin').read_bytes()
    stored=(folder/'progress.bin').read_bytes()
    check((inputs!=stored)==many and len(stored)==128,'Changed progress setup')
    selected=(folder/'rows.bin').read_bytes()
    expected=(bytes.fromhex('0001010003000500060c0709080009030a000b000d0d0e0011001400180119011b001e00')
              if many else bytes.fromhex('00010d0d' if old else '0001'))
    check(select(image,inputs)==selected==expected,'Wrong event list')
    scrolls=[(8376,0)]
    if many:
        scrolls.extend((8460+60*i,i) for i in range(1,13))
        scrolls.append((9360,11))
    check([(f,v) for f,k,v in frames if k=='list']==[(f,f'{i} {len(selected)//2}') for f,i in scrolls],
          'Changed journal scrolling')
    check([(f,v) for f,k,v in frames if k=='number']==[
        (f+j,f'3 {12+2*j} 2 {i+j+1}') for f,i in scrolls for j in range(6)],'Wrong visible row numbers')
    reads=[]
    for p in range(COLUMN,END,3):
        for off,pc in enumerate(('7B58','7B7C','7B9B')):
            if off==2 and not (old and p==COLUMN+3):
                continue
            reads.append((8376,f'{0xc00000+p+off:06X} {image[p+off]:02X} {pc}'))
    check([(f,v) for f,k,v in rows if k=='read']==reads,'Unexpected access in selector or tail')
    samples=[(f,v) for f,k,v in frames if k=='state']
    check([f for f,v in samples]==list(range(7830,end+1)),'Missed gameplay state')
    for f in range(8340,end+1,60):
        data=(folder/f'{f}.bin').read_bytes()
        check(len(data)==1280 and data[0x46a:0x4ea]==stored,'Progress flags changed')
    return samples


def _picture(folder,f):
    from PIL import Image
    with Image.open(folder/f'{f}.png') as im:
        return im.convert('RGB')


def verify(root,base,image,*,reference=ROOT/'reference'):
    from PIL import ImageChops
    check(apply(base)==image,'Expected isolated journal repair')
    result=verify_dictionary(base,image)
    original=r.rom_bytes()
    normal,more=reference/'normal',reference/'many'
    before,after,many=root/'control',root/'trial',root/'many'
    state=_check(normal,original)
    check(state==_check(before,base,old=True)==_check(after,image),'Changed state during journal visit')
    assisted=_check(more,original,many=True)
    check(assisted==_check(many,image,many=True),'Changed state while scrolling')
    for f in range(8340,9161,60):
        check((before/f'{f}.bin').read_bytes()==(after/f'{f}.bin').read_bytes(),'Changed party, progress or bag')
    for f in range(8400,8821,60):
        a,b,jp=(_picture(d,f) for d in (before,after,normal))
        check(ImageChops.difference(a,b).getbbox()==(98,226,219,250)
              and ImageChops.difference(jp,b).getbbox() is None,'Wrong correction to row two')
    for f in range(8400,9481,60):
        check(ImageChops.difference(_picture(more,f),_picture(many,f)).getbbox() is None,'Changed assisted journal')
    for f in (8520,8760,9240):
        a,b=[(p/f'{f}.vram').read_bytes() for p in (more,many)]
        check(len(a)==len(b)==65536 and a[0x52c0:0x79c0]==b[0x52c0:0x79c0]
              and a[0xa300:0xa600]==b[0xa300:0xa600],'Changed scrolling rows')
    expected=bytearray((before/'8520.vram').read_bytes())
    check(r.sha(expected[0x5940:0x5fc0])=='c0532c1b208f294eb5f4f345e2b92a11d2ea3e4efc34688055ba294e16b3f914',
          'Missing false Maximus row')
    expected[0x5940:0x5fc0]=bytes(0x680)
    for p in (0xa38c,0xa3cc):
        expected[p:p+52]=b'\0\x20'*26
    check(len(expected)==65536 and expected==(after/'8520.vram').read_bytes(),'Wrong repaired VRAM')
    for folder in (before,after):
        check(r.sha(_picture(folder,9060).tobytes()) in {
              '15906c8332ef65645906ebedfc755bd4edfbf8cc225d4e277654789481e8df20',
              '9b4fde8fa5a96521132a8b7239062d6ed8f2fbd35912df772045fa483838d0ec'},
              'Unexpected palace return')
    result.update(states=len(state),scroll_states=len(assisted),rows=18,shots=27,party=14)
    return result


def reference(root=ROOT/'reference'):
    """Capture both Japanese Rev 1 cases in an empty directory."""
    from concurrent.futures import ThreadPoolExecutor
    root.mkdir(parents=True)
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(capture,root/side,r.rom_bytes(),many=side=='many') for side in ('normal','many')]
        for job in jobs:
            job.result()


def labels(image):
    """Use only decoded SFC text and literal Steam matches for this inventory."""
    import sqlite3
    from contextlib import closing
    from . import sfc
    jp=r.rom_bytes()
    check(image[0x3d4c40:0x3d4fe8]==jp[0x3d4c40:0x3d4fe8],'Changed Event labels')
    check(image[0x3dfbea:0x3dfc02]==jp[0x3dfbea:0x3dfc02],'Changed Events heading')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        m={bytes.fromhex(k):v for k,v in db.execute('SELECT code,glyph FROM glyphs')}
        result=[]
        for i in range(36):
            pos=0x3d4c40+26*i
            text=''.join(sfc.decode(sfc.tokenize(image[pos:pos+26]),m)).rstrip()
            matches=db.execute('SELECT category,id,en FROM strings WHERE ja=?',(text,)).fetchall()
            result.append((i,text,matches))
    return result


def gallery(root,*,reference=ROOT/'reference'):
    import os
    ref=os.path.relpath(reference,root)
    digest=(root/'trial/image.sha256').read_text().strip()
    page=['''<!doctype html><meta charset="utf-8"><title>Events · Katarina's opening</title>
    <style>body{background:#111925;color:#eef4fb;font:17px/1.45 system-ui;margin:2em auto;max-width:1500px}
    img{width:100%;image-rendering:pixelated}h1,h2{color:#ffdc86}section{display:grid;gap:14px;
    grid-template-columns:repeat(auto-fit,minmax(min(370px,100%),1fr))}figure{margin:0}figcaption{font-weight:600;
    padding-bottom:.5em}p{max-width:90ch}code{color:#9dd3ff}</style>
    <h1>Events · Katarina’s opening</h1>
    <p>Only the top line about Baron Godwin belongs in this visit. A technique graphic in the
    English cartridge added a second objective about Maximus. Moving two graphic columns restores the
    list in Japanese Rev 1. The real Maximus objective still appears when the game requests it.</p>''',
    f'<p>Repaired image <code>{digest}</code></p>']
    def strip(items):
        page.append('<section>')
        for title,src in items:
            page.append(f'<figure><figcaption>{title}</figcaption><a href="{src}"><img alt="{title}" src="{src}"></a></figure>')
        page.append('</section>')
    strip([('Japanese Rev 1 · one objective',f'{ref}/normal/8520.png'),
           ('Before · extra objective','control/8520.png'),('After · one objective','trial/8520.png')])
    page.append('''<h2>Scrolling with 18 test objectives</h2>
    <p>This separate test briefly sets progress flags while the menu builds its list.
    It checks the original numbering, title colors, and Maximus on row 11.
    The screenshots do not establish that these objectives coexist during normal play.</p>''')
    strip([('First page · rows 1–6','many/8460.png'),('Two digits · rows 6–11','many/8820.png'),
           ('Final page · rows 13–18','many/9240.png')])
    page.append('<h2>Return to the field</h2>')
    strip([('Before','control/9060.png'),('After','trial/9060.png')])
    (root/'index.html').write_text('\n'.join(page))


def controls(image):
    """Recover the two independent parents from a combined 8 MiB image."""
    from . import sycamore_profile_fixed as profile
    portrait=profile.first.cart()
    fixed=profile.apply(portrait)
    def revert(source,changes):
        check(all(image[p:p+len(blob)]==blob for p,blob in changes),'Missing joined layer')
        chunks=[(p,source[p:p+len(blob)]) for p,blob in changes]
        return profile.age.funds.sycamore.h.join(image,image,chunks)
    setup=revert(portrait,profile.edits(portrait))
    journal=revert(fixed,edits(fixed))
    check(apply(journal)==image,'Unexpected journal composition')
    return setup,journal


def verify_joined(root,image):
    from . import sycamore_profile_fixed as profile
    setup,journal=controls(image)
    return dict(profile=profile.verify(root/'profile',setup,image,parent=r.sha(setup),candidate=r.sha(image)),
                journal=verify(root/'journal',journal,image))


def equipment(folder,image):
    from . import creation_cedar
    creation_cedar.capture(folder,image,0,driver='sycamore_events_equipment.lua')


def verify_equipment(folder,image):
    """Identify E01–03 shared readers. This check does not install any hooks."""
    from . import sycamore_profile_fixed as profile
    check((folder/'image.sha256').read_text().strip()==r.sha(image)==profile.SHA,'Wrong gear control')
    trace=r.read_trace(folder)
    check((8770,'done','8770') in trace,'Incomplete gear route')
    digits=[]
    colors=[]
    for f,k,v in trace:
        if k!='call':
            continue
        pc,ret,x,y,dest,count,n,*_=v.split()
        if pc=='C5CBA8':
            check(dest=='5400' and int(count,16)&255==2,'Wrong digit destination')
            digits.append((f,int(ret,16)-2,int(x,16)&255,int(y,16)&255,int(n,16)))
        if pc=='C5D818':
            colors.append((f,int(ret,16)-2,int(x,16)&255))
    check(digits==[
        (8076,0x67c1,8,22,3),(8076,0x67d6,8,24,3),
        (8078,0x6bc0,22,21,9),(8190,0x6bc0,22,21,10),
        (8370,0x6ebf,22,21,3),(8370,0x6ee1,22,23,3),
        (8494,0x63d9,29,3,1),(8494,0x63d9,29,5,1),
        (8496,0x6ebf,22,21,9),(8496,0x6ee1,22,23,4),
        (8498,0x67c1,8,22,9),(8498,0x67d6,8,24,4),
        (8498,0x68f6,10,22,6),(8498,0x691a,10,24,1),
        (8581,0x67c1,8,22,0),(8581,0x67d6,8,24,0),
        (8581,0x68f6,10,22,3),(8581,0x691a,10,24,3),
        (8672,0x67c1,8,22,0),(8672,0x67d6,8,24,0),
        (8678,0x67c1,8,22,0),(8678,0x67d6,8,24,0)],'Unexpected two-cell writes')
    check(colors==[(f,p,c) for f,c in ((8498,1),(8581,2))
                   for p in (0x68ff,0x6923,0x6946,0x6969)],'Changed comparison colors')
    return len(digits),len(colors)
