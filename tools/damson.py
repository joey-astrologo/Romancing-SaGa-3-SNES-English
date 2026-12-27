"""Check every pub layout and the numbered actor references."""
from PIL import Image
from . import checkpoint,damson_pub as u,damson_run as replay,rosemary_pub_pace as pace,field_inventory as audit,field_progress
from .story_images import DAMSON as image
from .remaster import check

r,base,ROOT,LINES=u.r,u.base,u.ROOT,u.LINES
read,SHA=image.read,image.SHA
LABELS={'robin':'Robin','minstrel':'The Minstrel','repeat':'Tatyana'}


def screen(path):
    with Image.open(path) as im:
        check(im.size==(256,224),'Pub resolution')
        colors=list(im.convert('RGB').getdata())
    return tuple({(n%256,n//256) for n,c in enumerate(colors) if c==target}
                 for target in [(255,255,255),(255,255,180)])


def check_window(body,key,i,old,new):
    x,y=body[1:3]
    above=body[7]&1
    short=key=='repeat'
    left,top=(x,y) if short else (min(10,max(0,x-3)),y if above else y-2)
    expected={(a+8*(left-3),b+8*(top-14)) for a,b in pace.letters(key)}
    earlier,original=screen(old/f'{i:03X}-30.png')
    pixels,border=screen(new/f'{i:03X}-30.png')
    check(expected==pixels and (not short or (earlier,original)==(pixels,border)),'Pub lettering')
    check((min(a for a,b in border),max(a for a,b in border))==(8*left+6,8*left+(121 if short else 169)),
          'Wrapped pub window')
    check(len(border)==len(original)+(0 if short else 128),'Incomplete outline')
    def tip(edges):
        y=(min if above else max)(b for a,b in edges)
        return {(a,b)for a,b in edges if b==y}
    check(tip(original)==tip(border),'Speaker pointer moved')
    lo,hi=replay.LIMITS[key]
    extra=int(i==0x6f9 and short)
    for t in (lo-1,lo,lo+1,hi,hi+1,hi+2):
        full=screen(new/f'{i:03X}-{t}.png')[0]==expected
        check(full==(lo+extra<=t<=hi+extra),'Reading time')
    return len(pixels)


def paired(before,cart,key,routes,spans,pairs):
    first=replay.MODES[key]
    step=replay.STEP[key]
    control,trial=(replay.folder(c,key)for c in (before,cart))
    rows=[]
    for c,path in ((before,control),(cart,trial)):
        check((path/'sha256.txt').read_text()==r.sha(c),'Different pub recording')
        rows.append([line.split()for line in (path/'field.tsv').read_text().splitlines()])
    start=replay.c.ENTRY
    check(len(rows[0])==len(rows[1])==first-start+len(u.PUBS)*step,'Missing samples')
    for t,(a,b) in enumerate(zip(*rows),start):
        check(a[0]==b[0]==str(t) and a[2:5]+a[9:12]+a[13:]==b[2:5]+b[9:12]+b[13:],
              'Changed input, party or random state')
        if t<first:
            check(a==b,'Changed approach')
    total=0
    for j,i in enumerate(u.PUBS):
        body,pc,_=routes[i]
        idx=first+j*step-start
        releases=[]
        for side,trace in enumerate(rows):
            branch=trace[idx:idx+step]
            check(branch[0][5]==f'{pc+0xc00000:06X}' and branch[1][1]==f'{i:03X}' and
                  all(x[-1]=='None'for x in branch),'Dismissal branch')
            target=spans[i][0] if side else routes[i][2]+0xc00000
            check(branch[1][5]==f'{target:06X}','Wrong branch address')
            check(any(x[1]=='B32' for x in branch)==(not side or key=='repeat'),'Japanese fallback')
            release=next(n for n,x in enumerate(branch)if x[7]=='0')
            check(all(x[7:9]==['0','0'] for x in branch[release:]),'Conversation still active')
            releases.append(release)
        extra=int(i==0x6f9 and key!='repeat')
        check(releases[1]-releases[0]=={'robin':105,'minstrel':70,'repeat':3}[key]-extra,'Pub return')
        total+=check_window(body,key,i,control,trial)
        name=f'{i:03X}-30.png'
        pairs.append((f'{LABELS[key]} · event {i:03X}',control/name,trial/name))
    return dict(pixels=total,frames=len(rows[0]),layouts=len(u.PUBS))


def review(cart):
    check(r.sha(cart)==SHA,'Wrong Damson image')
    check(r.sha(replay.ENTRY.read_bytes())=='32a4eca479378c5f29bfe86173fde1700b3a2585c82d86971ed71fdda7ba095f',
          'Different dismissal checkpoint')
    before=base.read()
    routes=u.original(cart)
    spans=audit.spans(cart)
    pairs=[]
    data={key:paired(before,cart,key,routes,spans,pairs)for key in replay.MODES}
    references={}
    residual,data['scan']=audit.scan(cart,references=references)
    check(residual==audit.scan(before)[0],'Different native fragments')
    check(references[0xb32]==set(u.PUBS)-{0x6f9}|{0x4d0} and references[0x49e]=={0x6f9},
          'Unexpected shared reply caller')
    groups=field_progress.original_inventory(set())
    data['actors']=audit.actor_audit(cart,groups)
    check(not (groups['unconfirmed']|groups['indexed'])&references.keys(),'Numbered call from new script')
    numbers=audit.sinon(cart)
    body="""<aside>Medlar on the left, Damson on the right. The fifteen pub events use
    the same Steam replies as Myules. The record count stays at 3,006.</aside>
    <h2>Where the windows go</h2><p>Each replay starts at the same Myules counter in Snes9x.
    The test supplies the selected companion and redirects the final dismissal check to
    each town’s own script. The backgrounds here are all Myules. Each speaker pointer
    keeps the original screen position. We still need to see these on their local maps.</p>
    <p>Robin gets 134 frames, the Minstrel 101 and Tatyana 39. The checks compare the first and
    last complete frames, the outline, and the party and controls through the return.</p>
    <h2 id="scenes">The three replies in all fifteen scripts</h2>"""
    return 'Pub farewells',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
        ('Verification',r.ROOT/'docs/damson.md'),('Sinon number test',numbers/'1513.png')],data


if __name__=='__main__':
    print(checkpoint.publish('Damson',ROOT,base,u.changes,SHA,review))
