"""Offline build checks for private ExHiROM milestones. No emulator or export by default."""
import json
from html import escape
from . import batch, cartridge, expanded_patch as patch, inventory_heading, sfc
from .remaster import check

r = patch.r
HEADERS = (0xffc0, 0x40ffc0)


def mirror_gaps(stock, cart, bank, start, stop, *, span=None, reserved=()):
    """Exclude potential long references and the fixed helper region of a reviewed mirror."""
    import re
    allowed={0x79:(0x0300,0x99e8),0x59:(0,0xb100),0x54:(0x5000,0xff00),0x58:(0,0x8900),0x51:(0,0xa000),0x56:(0,0xa000),0x7c:(0,0xe000),0x65:(0,0x8200),0x71:(0,0xad00),0x66:(0,0x9300),0x68:(0,0x6b00),0x70:(0,65536),0x76:(0,65536),0x7b:(0,65536),
             0x77:(0xc00,0xff00),0x78:(0,0xff00),0x4e:(0x1000,0xff00),0x64:(0,0xff00),
             0x52:(0,0xf000),0x50:(0,0xf000),0x63:(0,0xf000),0x60:(0,0xd000),0x57:(0,0xd500)}
    check(bank in allowed,'Invalid mirror')
    first,end=allowed[bank]
    if span is not None:
        check(first<=span[0]<span[1]<=end,"Invalid subrange")
        first,end=span
    check(first<=start<stop<=end,'Invalid mirror range')
    pc=bank<<16
    pristine=bytearray(stock[pc+first-0x400000:pc+end-0x400000])
    used=bytearray(65536)
    for a,b in reserved:
        check(first<=a<b<=end,'Invalid reservation')
        pristine[a-first:b-first]=cart[pc+a:pc+b]
        used[a:b]=bytes([1])*(b-a)
    check(cart[pc+first:pc+end]==pristine,'Changed mirror')
    used[:first]=bytes([1])*first
    used[end:]=bytes([1])*(65536-end)
    pattern=rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..'+re.escape(bytes([bank]))+rb'))'
    for image in (stock,cart):
        for m in re.finditer(pattern,image,re.S):
            n=int.from_bytes(m[1][:2],'little')
            lo,hi=max(n-8,0),min(n+9,65536)
            used[lo:hi]=bytes([1])*(hi-lo)
    check(not any(used[start:stop]),'Occupied reader position')
    used[start:stop]=bytes([1])*(stop-start)
    return [m.span() for m in re.finditer(b'\0{64,}',used)]


def fit(gaps, length):
    """Take the smallest sufficient run, preserving the remainder."""
    run=min(((b-a,a,b) for a,b in gaps if b-a>=length),default=None)
    check(run and length>0,'No free run for %d bytes'%length)
    _,a,b=run
    gaps.remove((a,b))
    gaps.append((a+length,b))
    return a


def font(cart):
    for start, data in ((cartridge.FINAL_WIDTHS, batch.WIDTHS), (cartridge.TRIAL_MASKS, batch.MASKS)):
        check(cart[start:start+len(data)] == data, 'Changed Bold font at %06X' % start)
    return len(batch.FONT)


def compose(parent, digest, changes):
    """Merge guarded (file offset, original bytes, replacement) records, then fix checksums."""
    patch.validate(parent, digest)
    cart = bytearray(parent)
    end = 0
    for pc, old, new in sorted(changes, key=lambda row: row[0]):
        stop = pc + len(new)
        check(len(old) == len(new) and end <= pc < stop <= len(parent), 'Invalid write at %06X' % pc)
        check(all(stop <= a or pc >= a+64 for a in HEADERS), 'Protected header or vector')
        check(parent[pc:stop] == old, 'Unexpected source at %06X' % pc)
        cart[pc:stop] = new
        end = stop
    image = inventory_heading.checksum(cart)
    font(image)
    return image


def verify(parent, digest, changes, image, expected, *, source=None):
    """Compare the whole independent result, including bytes outside the declared writes."""
    check(compose(parent, digest, changes) == image, 'Image differs from declared writes')
    source = r.rom_bytes() if source is None else source
    ips = patch.encode(source, image, expected)
    check(patch.apply(source, ips) == image, 'Patch round trip failed')
    return dict(parent=digest, source=r.sha(source), sha256=expected, patch=r.sha(ips),
                size=len(image), ips_bytes=len(ips), glyphs=font(image))


def text_rows(db, category, key, lines, pixels, height):
    """Check a plain Steam label against the actual row and pixel limits, before rasterizing."""
    row = db.execute('SELECT en FROM strings WHERE category=? AND id=?', (category,key)).fetchone()
    check(row and row[0] and ' '.join(row[0].split()) == ' '.join(' '.join(lines).split()),
          f'Source mismatch {category} {key}')
    check(0 < len(lines) <= height and 0 < pixels <= 224, 'Invalid panel size')
    packed = []
    for line in lines:
        check(line and all(c in batch.FONT for c in line), 'Unsupported glyph or substitution')
        check(batch.width(line) <= pixels, 'Label exceeds pixel budget')
        packed.append(batch.pack(line, (pixels+15)//16))
    return packed


def field_pages(db, line, slots, rows):
    """Plain matched field text only. Caller confirms event ownership and script boundaries."""
    row = db.execute('SELECT kind,ja_cells,en_cells FROM messages WHERE line=?', (line,)).fetchone()
    check(row and row[0] == 'text' and 1 <= slots <= 14 and rows > 0, 'Invalid field request')
    ja, en = [sfc.symbols(json.loads(raw)) for raw in row[1:]]
    check(all(not c.startswith('*') or c in ('*pause','*newline') for c in ja+en),
          'Requires a dedicated control or substitution check')
    check(ja.count('*pause') == en.count('*pause'), 'Pause count mismatch')
    check(all(c.startswith('*') or c in batch.FONT for c in en), 'Unsupported field glyph')
    result = batch.layout(en, slots, rows)
    check('pages' in result, f'Line {line} needs review: {result.get("issue")}')
    return result['pages']


def baseline():
    from . import chamomile as u
    from .chamomile_report import evidence
    recorded = evidence()
    image = (patch.latest.DEST/'RS3-English-Chamomile-ExHiROM.sfc').read_bytes()
    ips = (patch.latest.DEST/'RS3-JP-v1.1-to-English-Chamomile-ExHiROM.ips').read_bytes()
    check(image == u.read() and r.sha(ips) == u.IPS, 'Unexpected staged files')
    changes = []
    for mod, layer in zip((u.shore, u.stairs), u.layers()):
        old = mod.parent()
        changes.extend((a, old[a:a+len(d)], d) for a,d in layer['edits'])
    source = r.rom_bytes()
    data = verify(u.parent.read(), u.parent.SHA, changes, image, u.SHA, source=source)
    check(all(data[k] == recorded[k] for k in ('parent','source','sha256','patch'))
          and patch.apply(source, ips) == image, 'Proof and cartridge disagree')
    return image, data


def search_table(title,headers,rows):
    return """<details id="names"><summary>"""+escape(title)+"""</summary>
    <style>#names td,#names th{padding:.4em .8em;text-align:left;border-bottom:1px solid #475866}
    #names input{padding:.6em;margin:.6em 0;font:inherit}#names tr[hidden]{display:none}</style>
    <label>Filter by name, slot or source <input type="search" id="filter"></label>
    <output id="hits">"""+str(len(rows))+""" rows</output><div style="overflow:auto;max-height:55vh">
    <table><thead><tr>"""+''.join('<th>'+escape(k)+'</th>' for k in headers)+"""</tr></thead>
    <tbody>"""+''.join(rows)+"""</tbody></table></div>
    <script>document.querySelector('#filter').addEventListener('input', function(){
    const query=this.value.trim().toLowerCase()
    let n=0
    for(const row of document.querySelectorAll('#names tbody tr')){
      row.hidden=![...row.cells].some(cell=>cell.textContent.toLowerCase().includes(query))
      if(!row.hidden)n++
    }
    document.querySelector('#hits').textContent=n+' rows'
    })</script></details>"""


def report(folder, title, summary, pairs, links, proof):
    """One local gallery for the checkpoint. Pairs hold (title, before path, after path)."""
    from .fennel_preview import header, pic
    from pathlib import Path
    import os
    folder.mkdir(exist_ok=True, parents=True)
    out = [header(escape(title),'PRIVATE CHECKPOINT').replace('/ FENNEL /','/ TRANSLATION /'),'<nav>']
    for label, path in links:
        check(path.is_file(), 'Missing evidence '+str(path))
        url = Path(os.path.relpath(path,folder)).as_posix()
        out.append(f'<a href="{escape(url)}">{escape(label)}</a>')
    out.extend(['</nav>',summary])
    for caption,before,after in pairs:
        out.extend(['<h2>'+escape(caption)+'</h2><section>',pic(folder,before,'Before'),
                    pic(folder,after,'After'),'</section>'])
    out.append('<details><summary>Cartridge hashes</summary>')
    for name in ('source','parent','sha256','patch'):
        out.append(f'<p>{name} · <code style="overflow-wrap:anywhere">{proof[name]}</code></p>')
    return ''.join(out)+'</details></main></html>'


def staged(name,digest):
    cart=(patch.latest.DEST/f'RS3-English-{name}-ExHiROM.sfc').read_bytes()
    check(r.sha(cart)==digest,'Wrong '+name)
    return cart


def publish(name,folder,parent,edits,digest,review):
    """Verify and stage a private pair. Review evaluates the exact final image."""
    previous=parent.read()
    changes=edits(previous)
    cart=compose(previous,parent.SHA,changes)
    proof=verify(previous,parent.SHA,changes,cart,digest)
    title,body,pairs,links,evidence=review(cart)
    folder.mkdir(parents=True,exist_ok=True)
    log=folder/'verified.json'
    log.write_text(json.dumps(dict(evidence,cartridge=proof),indent=2)+'\n')
    rom,ips=patch.export(r.rom_bytes(),cart,digest,name)
    check(staged(name,digest)==cart and r.sha(ips.read_bytes())==proof['patch'],'Wrong staged pair')
    files=[('Private ROM',rom),('Japanese v1.1 IPS',ips),('Checks',log)]
    page=report(folder,name+' · '+title,body,pairs,files+links,proof)
    (folder/'index.html').write_text(page)
    return proof


if __name__ == '__main__':
    print(json.dumps(baseline()[1], indent=2))
