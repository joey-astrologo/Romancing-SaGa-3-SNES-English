"""Private, read-only search for Japanese outside the Blackberry translation ledger."""
from bisect import bisect_right
from collections import Counter, defaultdict
from contextlib import closing
import json
import re
import sqlite3
import struct

from . import army_text, discovery_art, field_branches, field_progress, regression as r, sfc, story_images
from .remaster import check

ROOT = r.WORK / 'phase7a2'
# Offsets are physical and half-open. Classify by original storage, independently of visibility.
FD = [(p, p+n*w, name) for name,p,w,n,_ in sfc.FIXED] + [
    (0x3d0140,0x3d0280,'Additional formations'), (0x3d495a,0x3d4c40,'Additional companies'),
    (0x3d4c40,0x3d52c0,'Journal'), (0x3d52c0,0x3d5740,'Orders'),
    (0x3d5740,0x3d58c0,'Army formations'), (0x3d58c0,0x3d5960,'Strategy'),
    (0x3df830,0x3df897,'Menu A glyphs'),(0x3df8ff,0x3df943,'Menu B glyphs')]
POOLS = {
    0x6000:(0x6200,186,'Help'), 0x7800:(0x7d00,537,'Business'),
    0x9800:(0x9a00,71,'Battle'), 0xa800:(0xa900,70,'Staff'),
    0xb000:(0xb094,74,'Tactics'), 0xc000:(0xc200,256,'Army'),
    0xf800:(0xf897,24,'Menu A'), 0xf8e3:(0xf943,14,'Menu B'),
    0xf976:(0xfa08,73,'Menu C')}
ARMY = (0x3ab1ea,0x3ab24c)
JP = re.compile('[ぁ-ヿ一-龯]')


def source():
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs = {bytes.fromhex(h):v for h,v in db.execute('select code,glyph from glyphs')}
        texts = [s or '' for s, in db.execute('select ja from strings union all select ja from messages')]
    glyphs.update({bytes.fromhex(k):v for k,v in army_text.KANJI.items()})
    return glyphs,texts


def vocabulary(glyphs,texts):
    reverse = sfc.reverse(glyphs)
    reverse.update({'へ':b'\x9e','べ':b'\xdd'})
    forms = defaultdict(set)
    for text in texts:
        for part in re.split(r'\[\*[^\]]*\]|\s+|⏸',text):
            for i in range(len(part)-2):
                for size in (3,4):
                    w = part[i:i+size]
                    if len(w)!=size or len(set(w))<2 or not JP.search(w):
                        continue
                    if all(ch in reverse for ch in w):
                        key = b''.join(reverse[ch] for ch in w)
                        if len(key)>=4:
                            forms[key].add('native')
                    if size==4 and all(JP.match(ch) for ch in w):
                        try:
                            forms[w.encode('shift_jis')].add('SJIS')
                        except UnicodeEncodeError:
                            pass
    return forms


def prefixes(forms):
    index = defaultdict(list)
    for key in forms:
        index[key[:4]].append(key)
    return index


def find(data,forms,index=None):
    if index is None:
        index = prefixes(forms)
    for i in range(len(data)-3):
        for key in index.get(data[i:i+4],()):
            if data.startswith(key,i):
                yield i,i+len(key),forms[key]


def independent(data,glyphs):
    # No remaster vocabulary requirement. Restrict single-byte runs to reduce noise.
    for m in re.finditer(rb'[\x51-\x81\xb8-\xca]{8,}|[\x82-\xb7\xcb-\xe5]{8,}',data):
        if len(set(m[0]))>=5:
            yield *m.span(),{'kana'}
    kanji = {k for k,v in glyphs.items() if len(k)==2 and re.fullmatch('[一-龯]',v)}
    for m in re.finditer(rb'(?=([\x20-\x23].[\x20-\x23].[\x20-\x23].))',data,re.S):
        if all(m[1][n:n+2] in kanji for n in (0,2,4)) and len(set(m[1][1::2]))>1:
            yield m.start(),m.start()+6,{'kanji'}


def merge(hits):
    groups = []
    for a,z,reasons in sorted(hits,key=lambda h:h[0]):
        if groups and groups[-1][1]>a:
            groups[-1][1] = max(groups[-1][1],z)
            groups[-1][2].update(reasons)
        else:
            groups.append([a,z,set(reasons)])
    return groups


def decode(raw,glyphs):
    out = ''
    p = 0
    while p<len(raw):
        n = 1+int(32<=raw[p]<=35)
        out += glyphs.get(raw[p:p+n],'·' if n==1 else '□')
        p += n
    return out


def tables(cart):
    """Both alignments, including arrays that do not begin on page boundaries."""
    import numpy as np
    for parity in (0,1):
        words = np.frombuffer(cart,dtype='<u2',count=(len(cart)-parity)//2,offset=parity).astype('i')
        step = np.diff(words)
        edges = np.flatnonzero(np.diff(np.r_[False,(step>=0)&(step<=192),False]))
        for a,b in edges.reshape(-1,2):
            if b-a>=10 and words[b]-words[a]>=20 and np.count_nonzero(step[a:b])>=8:
                i,j = parity+a*2,parity+b*2
                if i>>16==j>>16:
                    yield int(i),words[a:b+1].tolist()


def directories(cart,candidates):
    for off,(start,count,name) in POOLS.items():
        ptr,base = 0x3d0000+off,0x3d0000+start
        words = list(struct.unpack_from(f'<{count}H',cart,ptr))
        check(candidates[ptr]==words and words[0]==0,f'Unexpected directory {name}')
        yield ptr,base,name,words


def areas(cart,dirs):
    zones = FD.copy()
    for _,base,name,words in dirs:
        zones.append((base,base+words[-1],name))
    for bank in sfc.BANKS:
        ends = [z for _,_,a,z in sfc.event_ranges(cart) if a>>16==bank>>16]
        zones.extend([(bank,bank+2048,'Event offsets'),(bank+2048,max(ends),'Event script')])
    zones += [(a,a+2*len(words),'FD offsets') for a,_,_,words in dirs]
    zones.extend([(0x3ab226,0x3ab22e,'Leaderless'),(*ARMY,'Army diagnostic'),
                  (0x6aa6b,0xce9bc,'Audio region'),(0x228300,0x23f453,'Battle tiles'),
                  (0x26fa00,0x26fb59,'Sprite offsets'),(0x26fd00,0x26fdf0,'Sprite offsets')])
    zones += [(a,z,'Packed layout') for a,z in discovery_art.native.PACKED]
    zones += [(a,z,'Large sprites') for a,z in discovery_art.native.SPRITES[-4:]]
    return zones


def classify(a,z,zones,cart):
    if (cart[a-1:a+5]==bytes.fromhex('20 e5 a0 8e 64 0d') or
        cart[a-2:a+6]==bytes.fromhex('22 a3 b8 fe 22 5e be fe') or
        cart[a:a+4]==bytes.fromhex('20 bc 6a 60') or
        cart[a-1:a+3]==bytes.fromhex('c0 20 d0 f6')):
        return 'CPU instructions'
    return next((label for p,q,label in zones if p<=a and z<=q),'Outside')


def locate(cart,patched,glyphs,forms,zones):
    hits = merge([*find(cart,forms),*independent(cart,glyphs)])
    rows = []
    for a,z,why in hits:
        area = classify(a,z,zones,cart)
        text = (cart[a:z].decode('shift_jis',errors='replace') if why=={'SJIS'} else
                decode(cart[a:z],glyphs))
        rows.append(dict(start=a,end=z,zone=area,reason=sorted(why),
                         same=cart[a:z]==patched[a:z],reading=text))
    return rows


def crossrefs(cart,patched,candidates,rows,dirs):
    # Score distinct targets, not repeated offsets in blank slots.
    starts = [x['start'] for x in rows]
    def target(p):
        i = bisect_right(starts,p)-1
        return rows[i] if i>=0 and p<rows[i]['end'] else None
    known = {ptr:(base,name) for ptr,base,name,_ in dirs}
    arrays = []
    for pos,words in sorted(candidates.items()):
        bank = pos & 0xff0000
        end = pos+2*len(words)
        bases = {bank,end,bank+0x800,(end+255)&~255}
        if pos in known:
            bases = {known[pos][0]}
        scores = []
        for base in sorted(bases):
            hits = [target(base+w) for w in sorted(set(words))]
            labels = Counter(v['zone'] for v in hits if v and 'native' in v['reason'])
            scores.append((sum(labels.values()),base,labels))
        n,base,zones = max(scores,key=lambda x:x[0])
        arrays.append(dict(offset=pos,words=len(words),base=base,matches=n,zones=zones,
                           known=known.get(pos,(None,''))[1]))
    # A long read opcode and a plausible bank byte can also occur in data.
    refs = []
    for m in re.finditer(rb'(?=([\xaf\xbf\xcf\xdf]..[\xc0-\xff]))',cart,re.S):
        p = m.start()
        dst = int.from_bytes(m[1][1:],'little')-0xc00000
        hit = target(dst)
        if hit and 'native' in hit['reason']:
            refs.append(dict(offset=p,target=dst,zone=hit['zone'],same=m[1]==patched[p:p+4]))
    return arrays,refs


def compare(cart,patched):
    from . import field_inventory
    prior = json.loads((r.WORK/'phase7a/audit.json').read_text())
    check(prior['release']['build']['sha256']==r.sha(patched)==prior['menus']['sha256']
          and prior['release']['build']['source']==r.sha(cart),'Wrong audit parent')
    branches = field_branches.verify(patched)
    check(branches==prior['release']['branches'],'Branch inventory drift')
    scripts = set(json.loads((r.WORK/'cumin/coverage.json').read_text())['scripts'])
    inventory = field_progress.original_inventory(scripts)
    check(inventory['inspect']==set(field_branches.INLINE)|{0x48f},'Unknown original script')
    slots = {i:key for key,ids in inventory.items() for i in ids}
    events = [dict(id=f'{i:03X}',start=a,end=z,category=slots[i])
              for i,_,a,z in sfc.event_ranges(cart)]
    check(len(events)==len(slots)==3072,'Incomplete event partition')
    spans = field_inventory.spans(patched)
    native = prior['release']['native']
    check({f'{i:03X}' for i in scripts-spans.keys()}==set(native),'Missing installed event')
    messages = defaultdict(list)
    for row in prior['rows']:
        for event in row['events']:
            messages[event].append([row['line'],row['status']])
    for event in events:
        key = event['id']
        event.update(destination=spans.get(int(key,16)),native=native.get(key),steam=messages[key])
    labels = [dict(native=v['native'],group=v['group'],jp=v['japanese'],en=v['installed'])
              for v in prior['labels']]
    installed = {int(v['native'][3:],16)+0x3d0000:v['en'] for v in labels if v['native']}
    fixed = []
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        for category,i,p,raw,jp,en,alt in db.execute(
                'select category,slot,offset,raw,decoded,archive_en,unity_en from slots order by offset'):
            check(cart[p:p+len(raw)]==raw,'Source slot drift')
            fixed.append(dict(group=category,slot=i,start=p,jp=jp,steam=en,alternative=alt,
                              label=installed.get(p),same=patched[p:p+len(raw)]==raw))
    check(len(fixed)==sum(n for _,_,_,n,_ in sfc.FIXED),'Fixed slot inventory')
    return dict(fixed=fixed,events=events,counts=Counter(slots.values()),branches=branches,
                labels=labels,checks=prior['checks'],ending=prior['release']['ending'])


def layout_scan(cart,forms,glyphs):
    records = []
    index = prefixes(forms)
    for p,layouts in discovery_art.layouts(cart):
        hits = []
        for i,(_,cells,attributes) in enumerate(layouts):
            for which,blob in enumerate((bytes(t[0] for t in cells),bytes(t[1] for t in cells),attributes)):
                for a,z,why in merge(find(blob,forms,index)):
                    hits.append([i,which,a,sorted(why),decode(blob[a:z],glyphs)])
        records.append(dict(start=p,layouts=len(layouts),cells=sum(len(c) for _,c,_ in layouts),hits=hits))
    check(len(records)==64,'Incomplete layout pass')
    return records


def menus(cart,patched,dirs,glyphs):
    from . import staff_roll
    from . import battle_inventory
    army = army_text.roster(cart)
    battle = battle_inventory.directory(cart)
    staff = {slot:labels for _,_,slot,_,_,labels in staff_roll.rows(cart)}
    check(len(staff)==63,'Staff slot inventory')
    data = []
    for ptr,base,name,words in dirs:
        ranges = []
        for i,(a,z) in enumerate(zip(words,words[1:])):
            start,stop = base+a,base+z
            entry = dict(slot=i,start=start,end=stop,same=cart[start:stop]==patched[start:stop])
            if name=='Menu C':
                entry['reading'] = decode(cart[start:stop],glyphs)
                entry['calls'] = []
            if name=='Battle':
                entry['purpose'] = battle[i][-1]
            if name=='Army':
                check(army[i]['pc']==start,'Army directory mismatch')
                entry.update(group=army[i]['group'],source=army[i]['ja'],target=army[i]['target'])
            if name=='Staff':
                entry['credit'] = staff.get(i)
            ranges.append(entry)
        data.append(dict(pointer=ptr,base=base,name=name,entries=ranges))
    check(cart[0x5dce7:0x5dcef]==bytes.fromhex('bf00f8fd186997f8') and
          cart[0x5dcf9:0x5dd01]==bytes.fromhex('bfe3f8fd186943f9') and
          cart[0x5dd0c:0x5dd14]==bytes.fromhex('bf76f9fd186908fa'),'Menu decoder bases')
    menu = next(v['entries'] for v in data if v['name']=='Menu C')
    for m in re.finditer(rb'\xa9(.)\x20\x03\xdd',cart[0x50000:0x60000],re.S):
        slot = m[1][0]
        p = m.start()+0x50000
        check(slot<len(menu),'Unexpected label ID')
        menu[slot]['calls'].append([p,cart[p:p+5]==patched[p:p+5]])
    return data


def army_trial(cart,forced):
    check(cart[0x333f6:0x33401]==bytes.fromhex('202f208038a920c502d032')
          and cart[0x33419:0x3341c]==bytes.fromhex('203e3f'),'Army dispatch changed')
    if forced:
        return cart[:0x333fa]+b'\x06'+cart[0x333fb:]
    return cart


def capture(root,cart,script,extra):
    from . import teak_trade
    if not root.exists():
        teak_trade.capture(root,cart,script=script,extra=extra)
    check((root/'sha256.txt').read_text().strip()==r.sha(cart),'Wrong replay '+root.name)
    rows = [s.split('\t') for s in (root/'trace.tsv').read_text().splitlines()]
    check(rows[-1][1]=='done','Incomplete replay')
    return rows


def proof(folder,cart,patched):
    from PIL import Image, ImageChops
    out = {}
    for name,image in [('original',cart),('blackberry',patched)]:
        for force in (0,1):
            path = folder/f'{name}{force}'
            rows = capture(path,army_trial(image,force),'discovery_army.lua',
                           {'RS_ARMY_JP':str(int(name=='original')),'RS_FORCE_ARMY':str(force)})
            steps = [value for _,kind,value in rows if kind=='path']
            draws = [value for _,kind,value in rows if kind=='draw']
            check(steps==['C0B9B5','C30000','C3336C','C333F9']+
                  (['C33401','C33F3E','C34110'] if force else ['C33433']),'Army path')
            check(draws==(['FAB204','FAB20E','7F0097','FAB218','7F0097','7EF300','FAB242',
                            '7F0097','7F0097','FAB22E','FAB23E'] if force else []),'Army strings')
            out[path.name]=dict(path=steps,draws=draws,screen=r.sha((path/'screen.png').read_bytes()))
    with Image.open(folder/'original1/screen.png') as a, Image.open(folder/'blackberry1/screen.png') as b:
        diff = ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox()
        check(diff in (None,(145,59,153,69)),'Diagnostic labels changed')
        out['digit_difference'] = diff
    rows = capture(folder/'play',patched,'discovery_tiles.lua',
                   {'RS_TILE_FIXTURE':str(r.TEST/'bracket.lua'),'RS_BRACKET':'draw','RS_BRACKET_PLAY':'1'})
    tiles = [int(v[:6],16) for _,k,v in rows if k=='tile']
    check(any(0xec0000<=p<=0xec7fff for p in tiles) and 0xfef8c0 in tiles
          and [n for n,k,_ in rows if k=='battle']==['1667','3819']
          and ['4768','request','5CE'] in rows and rows[-1][0]=='9000','Tournament route')
    out['tournament']=dict(blocks=len(tiles),ranks=[p for p in tiles if 0xfefa00<=p<0xfefc00])
    return out


def run(folder=ROOT):
    folder.mkdir(parents=True,exist_ok=True)
    cart = r.rom_bytes()
    patched = story_images.BLACKBERRY.read()
    prior = compare(cart,patched)
    glyphs,texts = source()
    forms = vocabulary(glyphs,texts)
    candidates = dict(tables(cart))
    dirs = list(directories(cart,candidates))
    zones = areas(cart,dirs)
    rows = locate(cart,patched,glyphs,forms,zones)
    arrays,refs = crossrefs(cart,patched,candidates,rows,dirs)
    inventory = menus(cart,patched,dirs,glyphs)
    layouts = layout_scan(cart,forms,glyphs)
    known = {cart[p:p+10] for p in range(0x3d0000,0x3d0140,10)}
    loose = [dict(start=p,duplicate=cart[p:p+10] in known,reading=decode(cart[p:p+10],glyphs).strip(),
                  same=cart[p:p+10]==patched[p:p+10]) for p in range(0x3d0140,0x3d0280,10)]
    art = discovery_art.audit(cart,patched,glyphs,folder)
    discovery_art.gallery(cart,folder)
    discovery_art.staff_sheet(cart,folder/'staff.png')
    result = dict(original=r.sha(cart),blackberry=r.sha(patched),size=len(cart),glyphs=len(glyphs),
                  texts=len(texts),patterns=Counter(k for tags in forms.values() for k in tags),
                  inventory=prior,additional=loose,regions=zones,rows=rows,arrays=arrays,refs=refs,
                  directories=inventory,layouts=layouts,art=art,mesen=proof(folder,cart,patched))
    (folder/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
    return result


if __name__=='__main__':
    from . import discovery_report
    result = run()
    (ROOT/'index.html').write_text(discovery_report.render(result,ROOT))
    print(ROOT/'index.html')
