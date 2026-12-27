"""Inventory of C3:1CD7 and C3:1D18 army messages."""
from collections import Counter
from contextlib import closing
from struct import iter_unpack
import re
import sqlite3
from . import arnica as base
from .remaster import check

r=base.r
ROOT=r.WORK/'army-text'
START,DATA,END=0x3dc000,0x3dc200,0x3dd929
ARGS={0x25,0x26,0x2b,0x2c,0x31,0x32,0x36,0x39,0x3a,0x3c,0x3e,0x3f,0x40}
DYNAMIC={0x27,0x28,0x29,0x2a,0x2b,0x2c,0x31,0x38,0x39,0x3c,0x41,0x42,0x43,0x44}


def commands(data):
    i=0
    while i<len(data):
        k=data[i]
        n=1+(k<0x24 or k in ARGS)
        check(k<=0x46 or k>=0x50,'Unsupported control '+hex(k))
        check(i+n<=len(data),'Truncated cell')
        yield i,data[i:i+n]
        i+=n


def directory(cart):
    check(r.sha(cart[START:END])=='bb726f8fef22875637da4ecdb3a6e1e686b34a2b84bdc49ade3ead704f290cf2','Army message data')
    offsets=[DATA+u for u, in iter_unpack('<H',cart[START:DATA])]
    check(offsets[0]==DATA and offsets[-1]==END and len(offsets)==256,'Message extent')
    for i,(a,b) in enumerate(zip(offsets,offsets[1:])):
        check(a<b and cart[b-1]==0x2e,'Army boundary '+str(i))
        yield i,a,cart[a:b]


def sources():
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs={bytes.fromhex(k):v for k,v in db.execute('SELECT code,glyph FROM glyphs')}
        rows={i:(ja,en) for i,ja,en in db.execute("SELECT id,ja,en FROM strings WHERE category='battle'")}
    check(set(rows)==set(range(255)),'Steam army rows')
    return glyphs,rows


# Additional glyphs paired against the Steam Japanese text at these exact
# directory positions. No expansion of the general field dictionary.
KANJI=dict(zip('21f5 21c3 21de 239c 22a8 21e0 2363 22fd 21c4 22a3 22ab 2265 2225 239d 22d2 2332 2243 21a3 21fe 23ca 216b 2317 2343 231d 2398 2297 225b 21c7 227d'.split(),
               '官況告損害却点両効策了態混号功側選列信領親援線背裂統侵弱反'))
# Steam English still has Japanese for these rows. Use SFC operands,
# especially the friendly captain in 79 and the final button waits.
LOCAL={
 35:'$36$61The soldiers were fooled$24by the false report!$3a$60$2fThe unit is in disarray.$3a$60$2e',
 77:'$26$02$24Gate strength$45$3a$80$2e',
 79:'$26$02Battle report!$25$20$24The archers are$24ready to fire!$3a$80$26$02$2f$3c$01$24can now deploy$24archers!$3a$80$2e',
 86:'$26$01$24War cry!$3a$80$2e',
 87:'$26$02$24Coward...$3a$60$2e',
 89:'$26$01$24Fire volley 2!$3a$40$2f$24...Wait! Hold fire!$3a$40$2e',
 95:'$26$02$24Thunder$3a$80$2e',
 96:'$26$02Battle report!$25$20$24The weather in Loanne$24is getting worse...$3a$80$2e',
 98:'$26$03$24Wild Elephant$3a$80$2e',
 100:'$26$02$24The parent elephant helps!$3a$80$2e',
 101:'$26$02Tusk poachers$24spotted on the$24western plains!$3a$80$2e',
 102:'$26$01More troops than expected!$3a$80$2f$26$01We must$24proceed with$24caution...$3a$80$2e',
 104:'$26$01What?! Most of$24their soldiers$24are dummies?$3a$80$2f$26$01In that case,$24attack!$3a$80$2e',
 111:"$26$01We've lost too many!$24Fall back!$3a$80$2e",
 112:"$26$01They're wavering!$24Attack! Attack!$24Press on!$3a$80$2e",
 128:'Check$2e',
 188:'$26$02Battle report!$24The trebuchets are$24ready to fire!$3a$80$26$02$2f$3c$01$24can now deploy$24trebuchets!$3a$80$2e',
 189:'$26$01What?!$24Trebuchets?!$3a$80$2e',
 191:"$26$01I've been waiting...$24$46...$3a$60$24$3c$01...$3a$80$2f$2b$00$24All forces advance!$3a$60$2e",
 200:"$26$01$24Forward Attack!$3a$80$2f$26$00Then we'll use$24Rear Guard...$3a$80$2e",
 222:'Ugh...$3a$30$24You coward...$3a$60$2e',
 223:'Aah...$3a$60$2e',
 236:'$26$01Grrr! Grrr!$24Grrr! Grrr!$37$2f$26$02A horde of$24frenzied goblins$24is charging!$37$2e',
 237:'$26$01$2b$01?$24...You fool!$37$24You think you$2dcan win with$2dthat formation?!$37$2dAttack!$37$2e',
 250:"$26$02They're a rabble!$24They don't even$24have a commander!$2e",
}
TAG=re.compile(r'\$([\da-fA-F]{2})')


def clean(text):
    return TAG.sub('',text).replace('　','').replace(' ','')


def normalize(i,text):
    line=clean(text)
    if i in (38,78):
        line=line.replace('ー号','一号')
    if i in (52,69):
        line=line.replace('ヘ','へ').replace('ベ','べ')
    if i==66:
        line=line.removeprefix('１')
    if i==235:
        line=line.replace('ＶＳ','')
    if i==237:
        line=line.removesuffix('K')
    return line


def roster(cart):
    glyphs,rows=sources()
    glyphs.update({bytes.fromhex(h):g for h,g in KANJI.items()})
    local=set()
    out={}
    for i,pc,data in directory(cart):
        ja,en=rows[i]
        parts=list(commands(data))
        ctrl=[s for _,s in parts if 0x24<=s[0]<=0x46]
        check(ctrl.count(b'.')==1 and ctrl[-1]==b'.','Terminator '+str(i))
        decoded=''.join(''.join(f'${v:02x}' for v in s) if 0x24<=s[0]<=0x46 else glyphs[s] for _,s in parts)
        check(normalize(i,decoded)==normalize(i,ja),'Unmatched Japanese '+str(i))
        if clean(decoded).startswith('メッセージ'):
            check(clean(decoded)=='メッセージ'+str(i).translate(str.maketrans('0123456789','０１２３４５６７８９')),'Unexpected test slot')
            group='Numbered placeholder'
        elif not clean(decoded):
            group='Control only'
        else:
            if re.search('[ぁ-鿿]',en):
                local.add(i)
            if i in (4,58,235):
                group='Implemented'
            elif i==43:
                group='Partial award'
            elif any(s[0] in DYNAMIC for s in ctrl):
                group='Substitution'
            elif any(s[0] in (0x3b,0x2d,0x37,0x46) for s in ctrl):
                group='Speech and waits'
            else:
                group='Static'
        out[i]=dict(pc=pc,group=group,source=decoded,ja=ja,en=en,target=LOCAL.get(i,en),
                    controls=''.join(TAG.findall(decoded)).lower()!=''.join(TAG.findall(ja)).lower())
    check(local==set(LOCAL),'Missing Japanese-only edits')
    return out


def runs(pc,data):
    result=[]
    row=[]
    for off,cell in commands(data):
        if 0x24<=cell[0]<=0x46:
            if row:
                result.append(tuple(row))
                row=[]
        else:
            row.append(pc+off+len(cell))
    check(not row,'Missing terminator')
    return result


def direct(cart,index):
    """Candidate masks for unchanged runs of 14-pixel cells. A hit still needs a window check."""
    font=base.match.m.batch.FONT
    result={}
    for i,pc,data in directory(cart):
        row=index[i]
        if row['group']!='Static':
            continue
        blocks=runs(pc,data)
        labels=[s.strip()for s in TAG.split(row['target'])[::2] if s.strip()]
        if len(labels)!=len(blocks):
            continue
        masks=[]
        for title,addresses in zip(labels,blocks):
            points,width=base.match.m.latin.compose(title,font)
            check(points and all(1<=y<=14 for _,y in points),'Bad army outline')
            if width>14*len(addresses):
                break
            masks.append((title,addresses,width))
        else:
            result[i]=masks
    return result


def report(cart):
    from html import escape
    import json
    from .checkpoint import search_table
    from .fennel_preview import header
    index=roster(cart)
    fit=direct(cart,index)
    counts=Counter(x['group']for x in index.values())
    check(counts=={'Implemented':3,'Static':103,'Partial award':1,'Substitution':30,
                   'Speech and waits':16,'Numbered placeholder':87,'Control only':15},'Group totals')
    check(sum(x['controls'] for x in index.values())==43,'Control differences')
    rows=[]
    for i,x in index.items():
        label=x['group']
        if label=='Static':
            label+=' · candidate' if i in fit else ' · layout'
        if x['controls']:
            label+=' · controls differ'
        def display(s):
            return '<code>'+re.sub(r'(?:\$[0-9a-fA-F]{2})+',r'<span>\g<0></span>',escape(s))+'</code>'
        source='SFC draft' if i in LOCAL else 'Steam'
        target='—' if x['group']in('Control only','Numbered placeholder')else display(x['target'])
        details=''
        if i in LOCAL or x['controls']:
            details='<details><summary>Archive pair</summary>'+display(x['ja'])+'<br>'+display(x['en'])+'</details>'
        cells=[f'{i:03d}',f'FD:{x["pc"]&65535:04X}',escape(label),display(x['source']),
               source+'<br>'+target+details]
        rows.append('<tr>'+''.join('<td>'+c+'</td>' for c in cells)+'</tr>')
    ROOT.mkdir(exist_ok=True)
    page=header('Mass combat messages','ARNICA · SFC AND STEAM')
    page+='''<style>#names code{display:block;white-space:pre-wrap;overflow-wrap:anywhere;min-width:14em}
    #names td{vertical-align:top}#names span{color:#7dbfbd;font-size:.9em}
    #names td:nth-child(3){min-width:10em}</style>
    <nav><a href="../arnica/index.html">Army matchup</a><a href="../../docs/editorial.md">Editing list</a>
    <a href="inventory.json">Data</a></nav>
    <p>The cartridge has 255 entries. There are 153 with wording, 87 numbered placeholders and 15
    that only run commands. Entry 36 can still display a live value. All Japanese text was checked
    against Steam after allowing for spacing, shared glyphs and four game-specific exceptions.</p>
    <p>Victory, the formation prompt and the matchup have English. Attack awards are partial. The 149
    other text entries include 103 fixed messages, 30 with substitutions and 16 with special timing.</p>'''
    page+=f'''<p>Of the 103 fixed messages, {len(fit)} are candidates for insertion without moving any
    controls at 14 pixels per cell. The remaining {103-len(fit)} need layout work. These are offline
    estimates. None of these drafts are part of Arnica.</p>
    <p>Filter for “SFC draft” to review the 25 entries with Japanese still in Steam English.
    The 43 control differences compare the two Japanese versions. The SFC controls govern timing,
    windows, pauses and live substitutions. Expand the table to compare them.</p>'''
    page+=search_table('Browse the directory',('ID','Address','Handling','SFC Japanese','English'),rows)
    (ROOT/'index.html').write_text(page+'</main></html>')
    stats=dict(groups=counts,candidates=sorted(fit),controls=43,local=sorted(LOCAL))
    (ROOT/'inventory.json').write_text(json.dumps(dict(stats=stats,records=index),indent=2,ensure_ascii=False)+'\n')
    return stats


if __name__=='__main__':
    print(report(base.read()))
