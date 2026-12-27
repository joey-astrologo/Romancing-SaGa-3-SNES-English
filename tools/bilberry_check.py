"""Read back the original and translated debug labels, choices and output data."""
from . import bilberry as u,field_matches as matches,field_branches,latin,batch
from .trade_actions_check import image,trace
from .remaster import check

SHA='24bf07365191d49601e92896880b1e67f145355875b0eb3e69be37d42cba408f'


def screen(old,new,key):
    def ink(im,x0,x1,y0,y1):
        return {(x-x0,y-y0) for y in range(y0,y1) for x in range(x0,x1)
                for r,g,b in [im.getpixel((x,y))] if r==255 and g==b}
    check(old.size==new.size==(256,224),'Menu resolution')
    expected=set()
    for text,x,y in [('Debug',32,31),('On',32,47),('Off',32,63),('Map',112,63),
                     ('Avoid battles',32,79),('On',32,95),('Off',32,111),('Tile',112,111)]:
        expected.update((x-32+i,y-31+j) for i,j in latin.compose(text,batch.FONT)[0])
    check(ink(new,32,144,31,127)==expected,'Unexpected menu labels')
    for y,bit in zip((47,95),key):
        for i in (0,1):
            color=new.getpixel((33,y+16*i+4))
            check((color[0]==255 and color[1]<255)==(int(bit)==i),'Selected option')
    for y in (63,111):
        check(ink(old,146,210,y,y+16)==ink(new,144,208,y,y+16)!=set(),'Map or tile value')
    rect=(32,127,218,191)
    check(old.crop(rect).tobytes()==new.crop(rect).tobytes(),'Binary readout')
    return len(expected)


def trials(before,cart):
    count=0
    for key in u.CASES:
        old,new=(u.folder(c,key)for c in (before,cart))
        a,b=[trace(c,p)for c,p in ((before,old),(cart,new))]
        def events(log):
            return [(t,k,v)for t,k,v in log if k!='op']
        check(events(a)==events(b),'Diagnostic timing')
        x,y=map(int,key)
        check([v for _,k,v in a if k=='request']==['100','BFB',('BFC','BFD')[x],('BFE','BFF')[y]]
              and a[-2:]==[(1733,'result',f'{1-y} {1-x}'),(1745,'done','2')],'Diagnostic result')
        for log in (a,b):
            check([t for t,k,v in log if k=='op' and v.endswith(' 4F')]==
                  [1583,1591,1669,1676,1684,1697,1710,1723],'Diagnostic sampling times')
        count+=screen(image(old/'values.png'),image(new/'values.png'),key)
    return count


def verify(cart):
    before=u.base.read()
    check(u.r.sha(cart)==SHA,'Bilberry image')
    pixels=trials(before,cart)
    branch=field_branches.verify(cart)
    commands={}
    matches.scan.scan(cart,commands=commands)
    a,z=matches.scan.spans(cart)[u.ID]
    source=u.script(before)
    check(cart[a:z+1]==source.data+b'\0' and set(source.marks)=={p for p,v in commands[u.ID].items()if v},
          'Diagnostic event placement')
    return dict(pixels=pixels,branch=branch,choices=matches.choices(cart,commands),
                matches=matches.verify(cart,commands))


def review(cart):
    data=verify(cart)
    counts=data['matches']['counts']
    check(sum(counts.values())==802 and data['matches']['records']==568,'Unexpected match count')
    before=u.base.read()
    pairs=[]
    def add(key,name,caption):
        pairs.append((caption,u.folder(before,key)/(name+'.png'),u.folder(cart,key)/(name+'.png')))
    add('00','menu1','First choice')
    add('01','menu2','Second choice')
    for key in u.CASES:
        debug,avoid=[('On','Off')[int(v)]for v in key]
        add(key,'values',f'Debug {debug} · Avoid battles {avoid}')
    body="""<aside>Damson on the left · Bilberry trial on the right. This is a developer
    menu inside the original game. No new way to open it has been added.</aside>
    <p>Mesen loaded the Sinon tavern and supplied the original menu command. The game
    read the map and tile, handled both choices and wrote both settings. The four
    combinations returned the same values at the same time. The last four lines
    reproduce the original tile flags pixel for pixel.</p>
    <h2>What players see in shared choices</h2>
    <p>All 27 recruitment prompts have English text. Steam uses “Add to party.” in
    23 cases and “Recruit.” in four. Anna’s short introduction and longer topic list
    keep their respective wording. Both encounters with Buné offer “Talk it out.”
    Robin’s farewell reads “Robin out!” in both scripts.</p>
    <p>The original field archive contains 556 choice markers. The trial keeps 529
    in replacement events, including two beyond a return. The rest are 16 name rows,
    four forge rows, four redirected choices and the three tournament options
    still under review. A marker is one option in a script. It can appear many times
    or never appear on a given playthrough.</p>
    <details><summary>Why 802 Japanese matches do not count as 802 new passages</summary>
    <p>568 Steam records outside the Damson tally have a byte match in the SFC event
    archive. The table counts each matching location. One Steam record can match
    several locations. English checks compare fixed text without spacing or case.
    Matches within longer lines and variable names require context.</p>
    <table>"""
    labels={'number':'Numbered entries or short codes','same wording':'Wording present in the scene',
            'other wording':'Overlapping Steam text present in the scene','port exit':'Shared Leave option',
            'fragment':'Part of a longer translation or empty English fragment',
            'within dialogue':'Menu wording also found inside dialogue','Loquat':'Pending trials',
            'helper':'Japanese speech helpers','dormant':'Beyond the invitation return'}
    body+=''.join(f'<tr><td>{labels[k]}</td><td>{n}</td></tr>' for k,n in counts.most_common())
    body+='''</table><p>These checks do not cover Steam records without a byte match or establish
    that every branch can be reached.</p></details><h2 id="scenes">Diagnostic menu</h2>'''
    links=[('Ship and endings',u.r.WORK/'sloe/index.html'),('Outstanding trials',u.r.WORK/'loquat/index.html'),
           ('Anna',u.r.WORK/'starflower/index.html'),('Recruitment',u.r.WORK/'lunaria/index.html')]
    return 'Bilberry · Shared choices and diagnostic labels',body,pairs,links,data


def main():
    import json
    parent=u.base.read()
    cart=u.build(parent)
    proof=u.checkpoint.verify(parent,u.base.SHA,u.changes(parent),cart,SHA)
    title,body,pairs,links,data=review(cart)
    log=u.ROOT/'verified.json'
    log.write_text(json.dumps(dict(data,cartridge=proof),indent=2)+'\n')
    page=u.checkpoint.report(u.ROOT,title,body,pairs,[('Measurements',log)]+links,proof)
    (u.ROOT/'index.html').write_text(page)


if __name__=='__main__':
    main()
