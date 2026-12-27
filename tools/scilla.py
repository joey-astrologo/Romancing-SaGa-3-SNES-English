"""Verification and private report for live army calls."""
from . import army_calls as calls, checkpoint, cleome
from .remaster import check

base,r,live=calls.base,calls.r,calls.live
ROOT=r.WORK/'scilla'
SHA='641dbd7b979d77ffca795c64805759818d7172e38d00be0aec7cb528c5c3712c'
HASHES=base.SHA,SHA


def read():
    return checkpoint.staged('Scilla',SHA)


def verify(cart):
    from PIL import Image
    check(r.sha(cart)==SHA,'Wrong live calls')
    names=calls.names(cart)
    counts={}
    cases=live.verify_names(cart)
    for key,n in [('names',5265),('reserved',216),('scroll',177),('start',325)]:
        paths=cleome.folders(key,live.ROOT,HASHES)
        counts[key]=len(cleome.samples(key,n,{},HASHES,live.ROOT))
        if key=='start':
            continue
        for ident,times in live.samples(key).items():
            i,k=live.split(ident)
            title=calls.label(i,names[i][0 if k is None else k])
            masks=[title,*[calls.w.lettering(line,66) for line in calls.LINES[i]]]
            for j,_ in enumerate(times):
                a,b=[Image.open(d/f'{ident}-{j}.png').convert('RGB')for d in paths]
                base.base.same_art(a,b)
                rows=masks[j:j+3]if key=='scroll'else masks[:2]
                first=23 if i in (6,7,237)else 39
                expected={(x,first+16*y+dy)for y,mask in enumerate(rows)for x,dy in mask}
                # On the first scroll frame the top edge hides scanline 23.
                if key=='scroll' and j<2:
                    expected={(x,y-1)for x,y in expected if y>24}
                seen={(x,y)for y in range(23,71)for x in range(56,200)
                      if (x<192 or y<63) and b.getpixel((x,y))==(255,255,255)}
                check(seen==expected,f'Call {ident}/{j}, missing {len(expected-seen)}, extra {len(seen-expected)}')
                check(a.crop((192,63,200,71)).tobytes()==b.crop((192,63,200,71)).tobytes(),'Input arrow')
    previous=cleome.shared(cart,HASHES)
    for src,key,n,shots in [(base.beats,'beats',3053,105),(calls.w,'long',2782,99)]:
        before,after=cleome.folders(key,src.ROOT,HASHES)
        previous.append(len(cleome.samples(key,n,{},HASHES,src.ROOT)))
        pictures=list(before.glob('*.png'))
        check(len(pictures)==shots and all(f.read_bytes()==(after/f.name).read_bytes()for f in pictures),
              'Earlier army art '+key)
    return dict(calls=live.CALLS,live=cases,reserved=8,samples=counts,earlier=previous)


def review(cart):
    proof=verify(cart)
    def pair(title,key,ident,j=0):
        return (title,*(p/f'{ident}-{j}.png'for p in cleome.folders(key,live.ROOT,HASHES)))
    pairs=[pair(title,'names',i*256+k) for title,i,k in [
        ('Charge with Vee Shield',6,17),('Advance in Column',7,0),
        ('Forward Attack',67,12),('Command Retreat',67,10),('Countering Command Retreat',192,10),
        ('Monster Horde',237,27)]]
    pairs.extend(pair(title,'scroll',237,j)for j,title in enumerate(
        ('The challenge','First scroll','Second pause','Attack!')))
    text=f"""<p>Five new messages bring the army directory to 127 of 153 entries with wording.
    The game reads the formation or order during play. All 27 formations and 45 orders
    fit at their original Bold widths. The challenge in 237 is a draft for editing.</p>
    <p>We tested 171 name combinations and eight reserved examples by setting the order or
    formation in a saved battle. The scroll sequence shows all three button waits.
    {sum(proof['samples'].values()):,} new samples and {sum(proof['earlier']):,} earlier samples
    matched Bergenia. Full campaign playthroughs are still pending.</p>"""
    return 'Live army names',text,pairs,[('Timed reports',base.ROOT/'index.html')],proof


if __name__=='__main__':
    print(checkpoint.publish('Scilla',ROOT,base,calls.changes,SHA,review))
