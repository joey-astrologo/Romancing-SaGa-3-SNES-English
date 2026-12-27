"""Check the two missed passages, their callers and the remaining field runs."""
from PIL import Image,ImageChops
from . import medlar_scene as u,field_inventory,checkpoint,latin,batch,residents_check
from .story_images import MEDLAR as image
from .remaster import check

r,base,ROOT,LINES=u.r,u.base,u.ROOT,u.LINES
read,SHA=image.read,image.SHA
REMAINING={
    0x469:'Camp farewell fragment',0x472:'Camp punctuation',
    0x48e:'Alternate conversation after the return',0x490:'Travel response with Thomas',
    0x492:'Travel response about heading north',0x4b1:'Ellipsis',
    0x4f6:'Pidona fare punctuation and digits',0x553:'Alternate apology',
    0x852:'Three punctuation marks in camp',0xb32:'Alternate party replies in Myules',
}


def white(path):
    with Image.open(path) as im:
        check(im.size==(256,224),'Screen size')
        return {(i%256,i//256) for i,c in enumerate(im.convert('RGB').getdata()) if c==(255,255,255)}


def ink(lines,x,y):
    return {(x+a,y+b+16*j) for j,line in enumerate(lines)
            for a,b in latin.compose(line,batch.FONT)[0] if y+b+16*j<224}


def grail(before,cart,key,old,new):
    logs=[residents_check.trace(c,d) for c,d in ((before,old),(cart,new))]
    def values(log,name):
        return [s for _,k,s in log if k==name]
    for j,log in enumerate(logs):
        check(values(log,'request')==(['4E5','4E4'] if key=='other' else ['4E5']),'Grail caller')
        check(values(log,'done')==[str(4+j)] and values(log,'exit')==[['4208EF','6108EF'][j]],
              'Grail pauses or exit')
        ops=values(log,'op')
        check(sum(s.endswith(' 2C') for s in ops)==4+j and
              all((before,cart)[j][field_inventory.offset(int(s[:6],16))]==int(s[7:],16) for s in ops),
              'Grail execution')
    for name in ('start','state'):
        x,y=[values(log,name) for log in logs]
        check(len(x)==1 and x==y and len(x[0])==512,'Quest flags')
    check((old/'page1.png').read_bytes()==(new/'page1.png').read_bytes(),'Question changed')
    top=white(new/'page1.png')
    lines=u.source()[1]
    a,b,c=[u.residents.pages(line,14,4)[0] for line in lines[46151]]
    total=0
    for j,rows in enumerate((a,a+b,c),2):
        pixels=ink(rows,16,135)
        check(white(new/f'page{j}.png')==top|pixels,f'Grail page {j}')
        total+=len(pixels)
    laugh=ink(lines[46173],56,55)
    check(white(new/'page5.png')==white(old/'page4.png')==laugh,'Grail laugh')
    return dict(pixels=total+len(laugh),exits=[next(t for t,k,_ in log if k=='exit')for log in logs])


def forest(before,cart,key,old,new):
    f=u.forest
    t=u.TICKS[key]
    keys=(f.plan if key=='julian' else f.altplan)()[0]
    start=f.q.START
    check(r.sha(f.BASE.read_bytes())==f.q.STATE_SHA,'Forest checkpoint')
    rows=[]
    for c,d in ((before,old),(cart,new)):
        check((d/'sha256.txt').read_text()==r.sha(c) and d.with_suffix('.keys').read_bytes()==keys,
              'Forest cartridge or input')
        rows.append([line.split() for line in (d/'field.tsv').read_text().splitlines()])
    check(len(rows[0])==len(rows[1])==len(keys)-start,'Forest length')
    for tick,(x,y) in enumerate(zip(*rows),start):
        check(x[0]==y[0]==str(tick) and x[2:5]+x[7:8]+x[9:13]+x[14:]==y[2:5]+y[7:8]+y[9:13]+y[14:],
              'Forest progression')
        if t-1<=tick<=t+188:
            check((x[1],y[1])==('49F','978'),'Helper ID')
        else:
            check(x[1]==y[1],'Forest event')
        if t-1<=tick<=t+2:
            check((x[8],y[8])==('1','2'),'Helper call depth')
        else:
            check(x[6]==y[6] and x[8]==y[8],'Forest return')
        if not t-1<=tick<=t+5:
            check(x[5]==y[5],'Forest timing')
    check(rows[1][t+189-start][1]==('4A1' if key=='julian' else '4A0'),'Next forest scene')
    for tick in (t-8,t+65,len(keys)):
        check((old/f't{tick}.png').read_bytes()==(new/f't{tick}.png').read_bytes(),'Forest surroundings')
    total=0
    for delta,y in ((12,149),(28,181),(44,213)):
        name=f't{t+delta}.png'
        pixels=ink(('Eeek!',),24,y)
        check(white(new/name)==pixels,'Moving cry')
        with Image.open(old/name) as a,Image.open(new/name) as b:
            diff=ImageChops.difference(a.convert('RGB'),b.convert('RGB'))
            diff.paste(0,(24,y,72,y+16))
            check(diff.getbbox() is None,'Changed forest outside letters')
        total+=len(pixels)
    return dict(pixels=total,frames=len(rows[0]),tape=r.sha(keys))


def review(cart):
    check(r.sha(cart)==SHA,'Different Medlar image')
    before=base.read()
    residual,audit=field_inventory.scan(cart)
    check(residual.keys()==REMAINING.keys(),'Changed residual events')
    audit['glyphs']={f'{i:03X}':len(rows) for i,rows in residual.items()}
    data=dict(audit=audit)
    pairs=[]
    for key in u.CASES:
        old,new=(u.folder(c,key) for c in (before,cart))
        if key in u.TICKS:
            data[key]=forest(before,cart,key,old,new)
            for tick,label in ((12,'The cry'),(28,'Moving down the screen'),(65,'After the cry')):
                name=f't{u.TICKS[key]+tick}.png'
                pairs.append((key.title()+' · '+label,old/name,new/name))
        else:
            data[key]=grail(before,cart,key,old,new)
            for a,b,label in [(1,1,'The question'),(2,2,'First pause'),(2,3,'The Grail'),(3,4,'The warning'),(4,5,'Leonid laughs')]:
                title='First question' if key=='direct' else 'Alternate question'
                pairs.append((title+' · '+label,old/f'page{a}.png',new/f'page{b}.png'))
    table=''.join(f'<li>{i:03X} · {name} ({len(residual[i])})</li>'for i,name in REMAINING.items())
    body=f"""<aside>Persimmon on the left, Medlar on the right. Both events already contained
    English. The two restored Steam passages bring the count to 3,006 across 1,202 scripts.</aside>
    <p>Leonid pauses after “You are not mistaken,” and keeps that line visible for the rest
    of the sentence. Mesen starts both questions with temporary quest flags. Snes9x follows
    Julian from the camp checkpoint and uses an assisted setup for Monika.</p>
    <details><summary>Ten scripts to review after scanning {audit['selected']:,} field scripts</summary>
    <p>We checked {audit['candidates']:,} possible font commands against the cartridge reader.
    The counts below are remaining native glyphs. Some are intentional, such as the fare
    digits, and some are in branches the English version skips. This scan cannot prove
    which lines players encounter.</p><ul>{table}</ul></details>
    <h2 id="scenes">Leonid’s answer and Monika’s cry</h2>"""
    return 'The Holy Grail and the forest',body,pairs,[
        ('Progress',r.WORK/'cumin/progress.html'),('Verification',r.ROOT/'docs/medlar.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Medlar',ROOT,base,u.changes,SHA,review))
