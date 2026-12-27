"""Check and stage the remaining fixed army messages."""
from html import escape
from . import army_wide as w, checkpoint
from .remaster import check
base,r,t=w.base,w.r,w.t
ROOT=r.WORK/'cowslip'
SHA='301c0a69cb1f72f4492202dc36dd56c6d125ad5731e60554be187134d4074498'
HASHES=base.SHA,SHA


def read():
    return checkpoint.staged('Cowslip',SHA)


def same_art(a,b,banner=False):
    from PIL import ImageChops
    check(a.size==b.size==(256,224),'Window size')
    delta=ImageChops.difference(a,b)
    delta.paste((0,0,0),(8,159,248,175)if banner else (56,23,200,71))
    check(delta.getbbox() is None,'Other artwork changed')


def verify_long(cart,items):
    from PIL import Image
    paths=base.folders('long',w.ROOT,HASHES)
    states=base.samples('long',2782,{},HASHES,w.ROOT)
    times=w.schedule(cart)
    for i,(records,captions)in items.items():
        last=None
        current={}
        for k,(text,line,planes,end,page)in enumerate(captions):
            if last!=page:
                current={}
                last=page
            current[line]=planes
            row=states[i,times[i][k]-1]
            check(int(row[2],16)==end+0xc00000,'Wrong cursor')
            a,b=[Image.open(d/f'{i}-{k}.png').convert('RGB')for d in paths]
            same_art(a,b,line==20)
            # Every earlier row on this page must still be intact. The native
            # colored panel covers scanline 23, above the first white pixel.
            for y,(ink,outline)in current.items():
                seen={(x,j)for x in range(256)for j in range(16)
                      if b.getpixel((x,j+y*8-1))==(255,255,255)}
                check(seen==ink,f'Incorrect text {i}/{k}/{y}')
                for x,j in outline-ink:
                    if y==3 and j==0 and a.getpixel((x,23))==b.getpixel((x,23)):
                        continue
                    check(b.getpixel((x,j+y*8-1))==(0,0,0),f'Outline {i}/{k}/{y}')
    return len(states)


def verify(cart):
    from PIL import Image
    check(r.sha(cart)==SHA,'Wrong expanded notices')
    rows=w.src.roster(cart)
    original=w.src.direct(cart,rows)
    wrapped=w.flow.extra(cart,rows)
    long=w.plans(cart)
    fixed={i for i,v in rows.items()if v['group']=='Static'}
    check(set(original)|set(wrapped)|set(long)==fixed and
          len(original)+len(wrapped)+len(long)==len(fixed)==103,'Missing fixed messages')
    masks=t.placements(cart,wrapped,overhang=wrapped)
    shifts={pc+0xc00000:s for _,run,_,s,_ in masks.values() for pc in run}
    states=base.samples('wrapped',411,shifts,HASHES)
    base.verify_masks(base.folders('wrapped',hashes=HASHES),states,t.schedule(wrapped),masks)
    wide=verify_long(cart,long)
    direct=base.samples('direct',2451,{},HASHES)
    for i,entries in original.items():
        for k in range(len(entries)):
            a,b=[t.ROOT/h[:8]/'direct'/f'{i}-{k}.png'for h in HASHES]
            check(a.read_bytes()==b.read_bytes(),'Changed Cleome notice')
    survey=base.samples('survey',15168,shifts,HASHES)
    paths=base.folders('survey',hashes=HASHES)
    for i,ticks in t.cases('survey').items():
        check((i,ticks[0])in survey,'Missing final sample')
        a,b=[Image.open(d/f'{i}-0.png').convert('RGB')for d in paths]
        same_art(a,b,rows[i]['source'].startswith('$40'))
        if i in original:
            check(a.tobytes()==b.tobytes(),'Changed remaining Cleome artwork')
    count=sum(len(entries)for entries in original.values())
    messages=set(wrapped)|set(long)
    return dict(fixed=len(fixed),added=len(messages),drafts=sorted(messages&w.src.LOCAL.keys()),
                original=count,wrapped=len(masks),expanded=sum(len(c)for v,c in long.values()),
                transfers=sum(len(v)for v,c in long.values()),samples=[len(direct),len(states),wide,len(survey)],
                shared=base.shared(cart,HASHES))


def review(cart):
    proof=verify(cart)
    rows=w.src.roster(cart)
    simple=w.src.direct(cart,rows)
    wrapped=w.flow.extra(cart,rows)
    long=w.plans(cart)
    names={}
    cases={}
    records=[]
    for i in sorted(set(simple)|set(wrapped)|set(long)):
        key='long' if i in long else 'wrapped' if i in wrapped else 'direct'
        root=w.ROOT if i in long else t.ROOT
        lines=long[i][1] if i in long else (simple.get(i) or wrapped[i])
        names[i]=[entry[0]for entry in lines]
        cases[i]=[root/h[:8]/key for h in HASHES]
        links=' '.join(f'<a href="../{root.name}/{SHA[:8]}/{key}/{i}-{k}.png">{escape(line)}</a>'
                       for k,line in enumerate(names[i]))
        source='SFC draft' if i in w.src.LOCAL else 'Steam'
        build='Cleome' if i in simple else 'Cowslip'
        records.append(f'<tr><td>{i}</td><td>{links}</td><td>{source}</td><td>{build}</td></tr>')
    pairs=[(f'{i} · {names[i][k]}',*(p/f'{i}-{k}.png'for p in cases[i]))
            for i,k in [(13,0),(23,1),(25,2),(35,2),(74,6),(80,0),(80,3),(82,1),
                        (100,1),(119,0),(126,0),(126,2),(206,2),(221,2),(253,2)]]
    text="""<p>Cleome on the left and Cowslip on the right. All 103 fixed army messages now have English.
    Eight more fit the previous renderer. Another 33 use pre-drawn Bold tiles in the same battle frames.
    Open the table for all 205 captures. Each link shows the screen when that line or phrase finishes.</p>
    <p>Of the 41 additions, 34 use Steam wording and seven use SFC translations awaiting editing.
    In 80 the reaction remains visible while the question fills the rest of the panel.
    In 126 the original pause falls after “Looks like”. The two reveals share the same top row.</p>
    <p>These are assisted Snes9x encounters. The 103-message survey matched the earlier army, party,
    script and random samples. The test also checked the earlier formation, awards and matchup displays.
    Live substitutions, special speech and one partial award remain open. Full campaigns come later.</p>"""
    text+=checkpoint.search_table('Browse all 103 fixed messages',['ID','English · open a capture','Source','Build'],records)
    return 'Fixed army messages',text,pairs,[('Cleome',base.ROOT/'index.html'),('Directory',w.src.ROOT/'index.html')],proof


if __name__=='__main__':
    print(checkpoint.publish('Cowslip',ROOT,base,w.changes,SHA,review))
