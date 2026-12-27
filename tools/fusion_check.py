"""Verify Anna's menu routing, grants, help text, diagrams and the no-scroll branches."""
from . import fusion as f,latin
from .trade_actions_check import image
from .remaster import check
r=f.r


def ink(im,lines,x0=16,y0=15,width=224,highlight=None):
    expected={}
    white=(255,255,255)
    color=white if highlight is None else (255,highlight[1],highlight[1])
    for i,line in enumerate(lines):
        if line:
            fore=white if highlight is None or i!=highlight[0] else color
            expected.update({(x+x0,y+y0+16*i):fore for x,y in latin.compose(line,f.field_blocks.batch.FONT)[0]})
    actual={(x,y):im.getpixel((x,y)) for y in range(y0,y0+16*len(lines)) for x in range(x0,x0+width)
            if im.getpixel((x,y)) in (white,color)}
    check(expected==actual,'Fusion lettering')
    return len(actual)


def screens(path,case):
    pixels={}
    def draw(name,*args,**kwargs):
        pixels[name]=ink(image(path/(name+'.png')),*args,**kwargs)
    draw('page1',f.GREETING)
    if case=='short':
        draw('menu1',f.SHORT,96,135,144,(2,123))
        return pixels
    draw('menu1',f.TOPICS,40,15,176,(2,123) if case=='power' else (3,16))
    if case not in ('power','none'):
        pick=int(case) if case.isdigit() else 0
        draw('menu2',f.SPELLS,highlight=(pick,(82,255,115,24)[pick]))
    if case.isdigit():
        lesson,chart=f.LINES[0x990+pick]
        pages=f.LESSONS[lesson]
        for j,rows in enumerate(pages,2):
            draw(f'page{j}',rows)
        draw(f'page{len(pages)+2}',f.CHARTS[chart],16,111,128)
    else:
        pages=f.LESSONS[{'unknown':69060,'none':69031,'power':69403}[case]]
        for j,rows in enumerate(pages[:-1],2):
            draw(f'page{j}',rows)
        if case=='unknown':
            draw('end',pages[-1],16,31,144)
        else:
            draw('end',pages[-1])
    return pixels


def route(old,new,case):
    def values(log,key):
        return [v for _,k,v in log if k==key]
    for k in ('request','start','choice','restore','done'):
        check(values(old,k)==values(new,k),'Fusion branch '+k)
    choices=['2 3'] if case=='short' else ['2 6' if case=='power' else '3 6']
    chain=['800','846']
    if case!='short':
        chain+=['985']
        chain+=['99D','99E'] if case=='power' else ['98C']
    if case not in ('short','power','none'):
        pick=int(case) if case.isdigit() else 0
        choices.append(f'{pick} 4')
        chain+=['98D',f'99{pick}']
        if case=='unknown': chain.append('98E')
    check(values(new,'request')==chain and values(new,'choice')==choices,'Fusion menu targets')
    flags='00' if case=='none' else '02' if case=='unknown' else '0F'
    award=(32>>int(case)) if case.isdigit() else 0
    target=f'{flags} {192+award:04X} 0000'
    check(values(new,'start')==[flags+' 00C0 0000'] and values(new,'done')==[target]
          and values(new,'restore')==([target] if award else []),'Fusion unlock')
    pauses=[n for n,k,v in new if k=='op' and v.endswith(' 2C')]
    check(len(pauses)==(4 if case=='2' else 3 if award or case=='power' else 1),'Fusion waits')
    return dict(request=chain,choice=choices,pauses=pauses,grant=award,
                drift=[b-a for a,b in zip(*[[n for n,k,_ in log if k=='choice']for log in (old,new)])])


def verify(cart):
    parent=f.base.read()
    scripts=f.scripts(parent)
    audit=f.field_blocks.cartridge_audit.survey(cart)['73']
    marks=f.field_blocks.cartridge_audit.marker_set(0x730000,b''.join(
        cart[p:p+2048] for p in f.field_blocks.cartridge_audit.pool.TABLES))
    for n,s in scripts.items():
        a,z=audit['occupied'][f'{n:X}']
        check(cart[a:z+1]==s.data+b'\0' and marks.intersection(range(a,z))=={a+i for i in s.marks},
              'Fusion data or marker')
    results={}
    for case in f.CASES:
        logs=[]
        for c in (parent,cart):
            path=f.folder(c,case)
            check((path/'sha256.txt').read_text()==r.sha(c),'Fusion cartridge')
            logs.append(r.read_trace(path))
        results[case]=dict(route(*logs,case),pixels=screens(path,case))
    return dict(routes=results,lines={f'{n:X}':list(lines) for n,lines in f.LINES.items()},
                addresses={f'{n:X}':audit['occupied'][f'{n:X}'] for n in scripts},
                foreground=sum(sum(row['pixels'].values()) for row in results.values()))
