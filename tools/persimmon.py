"""Palace and army comparisons on the same private image."""
from PIL import Image
from . import persimmon_scene as u,persimmon_replay as replay,chicory_check,checkpoint,latin,batch
from .story_images import PERSIMMON as image
from .remaster import check
r,base,ROOT,LINES=u.r,u.base,u.ROOT,u.LINES
read,SHA=image.read,image.SHA


def palace(before,cart,role,origin):
    old,new=(u.folder(c,role) for c in (before,cart))
    for path,c in ((old,before),(new,cart)):
        check((path/'sha256.txt').read_text().strip()==r.sha(c),'Different palace image')
    with Image.open(new/'t80200.png') as im:
        chicory_check.ink(im.convert('RGB'),origin,(u.SUMMON,))
    for tick in (80600,80700):
        check((old/f't{tick}.png').read_bytes()==(new/f't{tick}.png').read_bytes(),'Interview mismatch')
    rows=[[line.split() for line in (p/'field.tsv').read_text().splitlines()] for p in (old,new)]
    check([len(v) for v in rows]==[80700-u.assist.GATE]*2,'Interview length')
    substitutions=[]
    for tick,(x,y) in enumerate(zip(*rows),u.assist.GATE):
        check(x[0]==str(tick) and x[:5]+x[7:8]+x[9:13]+x[14:]==y[:5]+y[7:8]+y[9:13]+y[14:],
              'Palace progression')
        if x[8]!=y[8]:
            check((x[1],x[8],y[8])==('B70','2','1'),'Unexpected nesting')
            substitutions.append(int(x[5],16))
    check(substitutions==list(range(0x7ed56d,0x7ed572)) and rows[1][80600-u.assist.GATE][1]=='B71',
          'NPC name or interview changed')
    return old,new


def lettering(path):
    with Image.open(path) as im:
        field=im.convert('RGB').crop((16,63,240,127))
    pixels={(i%224,i//224) for i,c in enumerate(field.getdata()) if c==(255,255,255)}
    expected=set()
    for i,line in enumerate(u.ROWS):
        x=0
        for word in line.split():
            ink,_=latin.compose(word,batch.FONT)
            expected.update((x+j,i*16+k) for j,k in ink)
            x+=batch.width(word)+1
    check(pixels==expected and len(pixels)==3885,'Report lettering')
    return len(pixels)


def army(before,cart):
    old,new=(replay.folder(c) for c in (before,cart))
    for path,c in ((old,before),(new,cart)):
        check((path/'sha256.txt').read_text()==r.sha(c),'Wrong campaign recording')
    battle=(old/'battle.tsv').read_bytes()
    check(battle==(new/'battle.tsv').read_bytes(),'Troops, random state or party changed')
    keys=[(str(j),str(t))for j,last in replay.RUNS for t in range(40376,last+1)]
    check([tuple(row.split()[:2])for row in battle.decode().splitlines()]==keys,'Missing combat samples')
    logs=[[line.split() for line in (p/'field.tsv').read_text().splitlines()] for p in (old,new)]
    fields=[(str(j),str(t)) for j,last in replay.RUNS for t in range(replay.START,last+1)
            if t<=40400 or t>=49000]
    check(len(logs[0])==len(logs[1])==len(fields),'Missing field samples')
    for key,x,y in zip(fields,*logs):
        tick=int(key[1])
        check(tuple(x[:2])==tuple(y[:2])==key and x[4]==y[4],'Different player data')
        if 39488<=tick<=40044:
            check((x[2],y[2])==('085d','0977'),'Report routing')
        else:
            check(x==y,'Changed field event')
        if tick==40377:
            check(y[2:4]==['085c','fc31d8'],'Different battle entry')
        if key==('39514','50915'):
            check(y[2:4]==['0b49','fcc8cc'],'Missing Loanne return')
    paths={p.name for p in old.glob('*.png')}
    check(len(paths)==35 and paths=={p.name for p in new.glob('*.png')},'Missing campaign pictures')
    check({n for n in paths if (old/n).read_bytes()!=(new/n).read_bytes()}==
          {'0-39664.png','0-39914.png'},'Unrelated image changed')
    return dict(samples=len(keys),pictures=len(paths),pixels=lettering(new/'0-39664.png'),
                battle=r.sha(battle),fields=len(fields))


def review(cart):
    check(r.sha(cart)==SHA,'Different combined image')
    before=base.read()
    data=army(before,cart)
    a,b=(replay.folder(c) for c in (before,cart))
    pairs=[(label,a/(key+'.png'),b/(key+'.png')) for key,label in (
        ('0-39664','Godwin’s forces · full report'),('0-40120','Returning to orders'),
        ('39525-43000','Early press · troop positions at defense'),
        ('39514-51630','After victory · back in Loanne'))]
    for role,name,origin in [('B60','Mikhail',(64,127)),('B61','Monika',(56,39))]:
        left,right=palace(before,cart,role,origin)
        pairs.extend([(name+' · '+label,left/f't{tick}.png',right/f't{tick}.png')
                      for tick,label in [(80200,'Julian’s summons'),(80600,'the interview')]])
    body="""<aside>Citron on the left, Persimmon on the right. Snes9x starts from saved
    checkpoints. The palace comparisons select each branch with a temporary flag.</aside>
    <h2>One window and one button press</h2><p>Three pixels between words fit the entire Steam
    report in the original window. The letters keep their normal size. The script reaches the end of the report
    seven frames later. All four input schedules reach combat on the same frame as before.</p>
    <p>The old two-page trial changed troop positions. This version matches 35,770 paired
    samples of troop memory, random state and party data across four input schedules.
    One schedule led to victory and two to defeat on both cartridges. The fourth stops at defense.</p>
    <h2 id="scenes">Screens from both cartridges</h2>"""
    return 'Godwin’s forces and Julian’s summons',body,pairs,[
        ('Progress',r.WORK/'cumin/progress.html'),('Verification',r.ROOT/'docs/persimmon.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Persimmon',ROOT,base,u.changes,SHA,review))
