"""Apply the sisters and Katarina audience layers to the revised command reader."""
from . import magnolia_guard as g, throne_katarina as scene, sycamore_digits as funds
from .remaster import check

m=g.m
r=m.r
ROOT=r.WORK/'catalpa'


def add_scene(image,base,part):
    result=part.build(base)
    check(r.sha(result)==part.SHA,'Wrong source chapter')
    edits=[(a,result[a:b])for a,b in part.AREAS]
    check(m.s.h.join(base,base,edits)==result,'Incomplete audience ranges')
    return m.s.h.join(image,base,edits),result


def combine(image):
    check(r.sha(image)==g.FINAL,'Wrong Magnolia layer')
    base=scene.s.SOURCE.read_bytes()
    check(r.sha(base)==m.j.COMBINED['BB'],'Wrong pace')
    def apply(rom):
        combined,sisters=add_scene(rom,base,scene.s)
        return add_scene(combined,sisters,scene)[0]
    chapter=apply(image)
    original=funds.CART.read_bytes()
    changes=funds.edits(original)
    check(r.sha(m.s.h.join(original,original,changes))==funds.SHA,'Wrong menu study')
    full=m.s.h.join(chapter,original,changes)
    check(full==apply(m.s.h.join(image,original,changes)),'Overlapping layers')
    return chapter,full


CHAPTER='c01f8b886853d64af8c1f1b0d54b19436585ca188603c01608c0214d4f0d8147'
SHA='6edc5603762ded8f6e05515d44b843149715203646dc9dc5bbb6d701604daa02'


def palace(root,image,*,candidate=SHA):
    import shutil
    check(candidate in (CHAPTER,SHA) and r.sha(image)==candidate,'Wrong audience trial')
    shutil.copytree(scene.ROOT/'evidence/control',root/'control')
    scene.capture(root/'trial',image,candidate=candidate)
    with m.ThreadPoolExecutor(2)as pool:
        probes=pool.submit(scene.t.probes,root,image)
        for slot,name in scene.EDITS:
            scene.capture(root/f'edit{slot}-{name}',image,candidate=candidate,checkpoint=root/'trial/address.bin',
                          slot=slot,name=name)
        probes.result()


def verify_palace(root,image,*,candidate=SHA):
    base=scene.SOURCE.read_bytes()
    check(r.sha(base)==scene.PARENT and r.sha(image)==candidate and (root/'test.sfc').read_bytes()==image,
          'Wrong Catalpa checks')
    return dict(controller=scene.verify_pair(root,base,candidate=candidate),
                edits=scene.verify_edits(root,base,candidate=candidate),routing=scene.verify_probes(root,base,image))


def digits(root,image,*,candidate=SHA):
    check(r.sha(image)==candidate,'Wrong Funds candidate')
    with m.ThreadPoolExecutor(3)as pool:
        jobs=[pool.submit(funds.creation_cedar.capture,root/'after',image,0,driver='sycamore_digits.lua'),
              pool.submit(funds.laurel_time.multiple,root/'saves',image)]
        jobs.extend(pool.submit(funds.item_forest.capture,root,'forest',image,i,follow=True)for i in range(8))
        for job in jobs:
            job.result()


def check_digits(root,image,*,candidate=SHA):
    check(r.sha(image)==candidate,'Wrong Funds cartridge')
    v=funds._verify_mesen((funds.ROOT/'before',root/'after'),image)
    funds._verify_saves(root,image)
    for i in range(8):
        old,new=(p/'forest'/str(i)for p in (funds.CART.parent,root))
        a=funds.forest_outcome.record(old,m.s.PUNCT,i)
        b=funds.forest_outcome.record(new,candidate,i)
        check(a==b,'Different forest state '+str(i))
        for name in funds.item_forest.frames(i,True,None).values():
            if name=='party':
                funds._ink([p/'party.png'for p in (old,new)],image,100)
            else:
                funds._same((old,new),name+'.png')
    return v


def save_panels(root,image,refs,*,candidate=SHA):
    """Prove each changed Funds digit before reusing a menu for an ABC comparison."""
    check(r.sha(image)==candidate,'Wrong wallet reference')
    result=refs.copy()
    for key in (*r.LIBRETRO,'multi'):
        path=root/'saves'/('elm' if key=='multi' else key+'-save-elm')
        check((path/'image.sha256').read_text().strip()==candidate,'Wrong current save panel')
        for label in (('menu','saved')if key=='multi' else ('menu',)):
            before=refs[key,label]
            after=path/(label+'.png')
            if key=='bsnes':
                blended(before,after,image)
            else:
                funds._ink((before,after),image,100)
            result[key,label]=after
    return result


def keyboard(root,image,*,candidate=SHA):
    from . import camp_widths
    check(r.sha(image)==candidate,'Unknown Catalpa')
    m.s.h.h.larch.yew.ash.camp_spaces.capture(root/'camp',image)
    camp_widths.capture(root/'camp/widths',image,candidate=candidate)


def party_menus(root,image,*,candidate=SHA):
    m.s.menus(root,image,candidate=candidate)
    return check_menus(root,image,candidate=candidate)


def check_menus(root,image,*,candidate=SHA):
    return {mode:m.s.selector.verify_menu(root/'menus',image,mode,candidate=candidate,funds=True)
            for mode in m.s.h.levels.MODES}


def blended(before,after,image):
    """Check bsnes's adjacent-pixel blending against the verified Snes9x ink."""
    from PIL import Image,ImageChops
    ordinary=funds.CART.parent/'B/slots/menu.png'
    compact=funds.ROOT/'saves/slots/menu.png'
    funds._ink((ordinary,compact),image,100)
    shots=[]
    # bsnes darkens both pixels touching a stroke. Only an interior
    # stroke has two ink samples. All other colors belong to the paper.
    edges={(47,38,16),(75,75,56),(56,47,16),(75,66,38),(56,47,23),(56,56,23)}
    for src,ref in ((before,ordinary),(after,compact)):
        with Image.open(src)as first,Image.open(ref)as second:
            a,b=first.convert('RGB'),second.convert('RGB')
        check(a.size==b.size==(512,224),'Unexpected Funds resolution')
        mask={}
        for y in range(191,207):
            for x in range(352,432):
                ink=tuple(b.getpixel((x-i,y))==(8,8,8) for i in (0,1))
                n=sum(ink)
                color=a.getpixel((x,y))
                check((color==(2,2,2) if n==2 else color in edges if n else color[0]>=132),
                      f'Wrong bsnes Funds pixel at {x},{y}')
                if n:
                    mask[x,y]=ink
        check(len(mask)==103,'Wrong blended ink area')
        shots.append((a,mask))
    diff=ImageChops.difference(shots[0][0],shots[1][0])
    old,new=shots[0][1],shots[1][1]
    for xy in old.keys()|new.keys():
        if old.get(xy)!=new.get(xy):
            diff.putpixel(xy,(0,0,0))
    check(diff.getbbox() is None,'Changed pixels outside Funds')


NAMES=tuple((i,n) for i in (0,1,2,3,4,6,7)for n in ('I','W','Jo','WW','Luna','WWWWWWWW'))


def extended(root,image):
    from unittest.mock import patch
    check(r.sha(image)==SHA,'Unexpected audience')
    with patch.object(scene,'EDITS',NAMES):
        for slot,name in NAMES:
            path=root/f'edit{slot}-{name}'
            if (slot,name) not in ORIGINAL:
                scene.capture(path,image,candidate=SHA,checkpoint=root/'trial/address.bin',slot=slot,name=name)


ORIGINAL=scene.EDITS


def check_name(root,slot,name,info,sisters,*,candidate=SHA):
    d=root/f'edit{slot}-{name}'
    rows,_=scene.read(d,candidate,assisted=True)
    scene.bounds(rows,info['limit'])
    check(all(row[13]==scene.a.camp_widths.encoded(name).hex()for row in rows),'Changed edit')
    scene.t.panels(d,slot,name)
    scene.s.f.panels(d,slot,name)
    julian=m.j.panels(d,name if slot==0 else 'Julian')
    before=(scene.s.ROOT/'evidence' if slot in scene.s.SLOTS else root)/f'before{slot}-{name}'
    old,_=scene.s.read(before,scene.s.PARENT,assisted=True)
    check(len(old)<=len(rows) and all(u[:5]==v[:5] and u[7]==v[7] and u[10:12]==v[10:12] and u[13]==v[13]
          for u,v in zip(old,rows)),'Changed assisted party or map')
    scene.s.borders(before,d)
    sister=scene.s.panels(d,slot,name) if slot in scene.s.ACTORS else scene.s.panels(d)
    exchange=scene.s.exchange(rows,sisters,slot,name)
    end=scene.panels(d,slot,name) if slot in scene.ACTORS else scene.panels(d)
    stop=scene.speech(rows,info,slot,name)
    holds={}
    for pc,n in ((0x55545e,180),(0x5554da,164),(0x55557d,112),(0x5555a6,76)):
        hits=[int(row[0])for row in rows if int(row[5],16)==pc]
        check(hits and hits==list(range(hits[0],hits[0]+n)),'Changed automatic reply')
        holds[f'{pc:06X}']=hits[0]
    return dict(julian=julian,sisters=sister,times=exchange,ending=end,stop=stop,holds=holds)


def names(root,*,candidate=SHA):
    info=scene.compile_event(scene.SOURCE.read_bytes())
    sisters=scene.s.compile_event(scene.s.SOURCE.read_bytes())
    return {f'{slot}-{name}':check_name(root,slot,name,info,sisters,candidate=candidate)for slot,name in NAMES}


def name_controls(root):
    """Replay the same edits before the sisters' speech changed languages."""
    from unittest.mock import patch
    sisters=scene.s
    base=sisters.SOURCE.read_bytes()
    check(r.sha(base)==sisters.PARENT,'Wrong B59 control')
    checkpoint=sisters.ROOT/'evidence/control/address.bin'
    with patch.object(sisters,'EDITS',NAMES):
        for slot,name in NAMES:
            if slot in sisters.SLOTS:
                continue
            sisters.capture(root/f'before{slot}-{name}',base,candidate=sisters.PARENT,
                            slot=slot,name=name,checkpoint=checkpoint)


def build():
    chapter,image=combine(g.protected(m.build()))
    check(r.sha(chapter)==CHAPTER and r.sha(image)==SHA,'Wrong Catalpa assembly')
    return image


def capture(root):
    image=build()
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(image)
    palace(root,image)
    extended(root,image)
    name_controls(root)
    digits(root,image)
    keyboard(root,image)
    party_menus(root,image)
    m.campaign(root,image,candidate=SHA)
    m.wide.capture(root/'spells',m.wide.CART.read_bytes(),image,candidate=SHA,workers=3,
                   controls=m.wide.ROOT/'control')
    m.s.save_matrix(root,image)


def verify(root):
    from . import story_map
    image=build()
    check(image==(root/'test.sfc').read_bytes(),'Mismatched trial')
    report=dict(sha256=SHA,palace=verify_palace(root,image),edits=names(root),funds=check_digits(root,image),
                camp=m.s.check_camp(root,image),menus=check_menus(root,image),
                spells=m.wide.spell_checks(root/'spells',m.wide.CART.read_bytes(),image,candidate=SHA),
                safety=m.s.safety(root/'safety',image,audience='katarina'))
    report.update(m.campaign_results(root,image,candidate=SHA))
    report['sources']=story_map.write(root,root/'extra',SHA,'Catalpa',throne=True,audience='katarina')
    return report


def gallery(root,report):
    import json,os
    check(report['sha256']==SHA,'Wrong replay set')
    def src(path):
        check(path.is_file(),'Missing picture '+str(path))
        return os.path.relpath(path,root)
    def panel(label,path):
        return f'<figure><figcaption>{label}</figcaption><img loading="lazy" src="{src(path)}" alt="{label}"></figure>'
    def pair(title,old,new,first='Earlier trial'):
        return f'<h3>{title}</h3><section>'+panel(first,old)+panel('Catalpa',new)+'</section>'
    parts=['''<!doctype html><html lang=en><meta charset="utf-8"><meta name=viewport content="width=device-width, initial-scale=1">
<title>Catalpa · Several days later</title><style>
body{margin:auto;max-width:1080px;padding:3vw;background:#101e26;color:#f4f0e4;font:17px/1.55 system-ui}
a,small,output,figcaption{color:#99ddce}h1,h2{color:#ffdfaa;font:2.3rem Georgia;margin:.8em 0 .3em}
h1{font-size:clamp(2.6rem,7vw,5rem);margin:.22em 0}nav{display:flex;gap:1em;flex-wrap:wrap}
h2{border-top:1px solid #41626b;padding-top:.65em}h3{margin-bottom:.3em}
figure{margin:0}figcaption{margin:.3em 0}img{width:100%;display:block;image-rendering:pixelated}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,365px),1fr));gap:1em}
select{font:inherit;color:#fff;background:#23444d;padding:.4em;border-radius:.4em}p{max-width:75ch}
</style><small>ROMANCING SAGA 3 &nbsp; / &nbsp; CATALPA &nbsp; / &nbsp; PRIVATE TRIAL</small>
<h1>Several days later…</h1>
<nav><a href="#palace">At the throne</a><a href="#names">Try 42 names</a><a href="#party">Party Funds</a>
<a href="spells/index.html">42 spells</a><a href="results.json">Test results</a></nav>
<p>Khalid’s route continues through Ellen, Sarah and Katarina to the time card. These captures come from controller runs. The name comparison and wallet limits use assisted inputs.</p>''']
    parts.append(f'<a href="{src(r.WORK/"story-map/catalpa/index.html")}">Explore all 268 tracked Steam records</a>')
    parts.append('<h2 id="palace">At the throne</h2>')
    for i,title in enumerate(('Ellen','Sarah','Katarina','The reward','Khalid','The time card'),11):
        earlier=scene.s.ROOT/'evidence/control' if i<13 else root/'control'
        filename=f'speech{i}.png'
        parts.append(pair(title,earlier/filename,root/'trial'/filename))
    parts.append('''<h2 id="names">One edited name at a time</h2>
<p>Each run restores a palace checkpoint and changes one character’s name. The top window follows its speaker as she walks. Its position matches the original game with the same edit.</p>
<label>Comparison <select id="choice"></select></label>
<section><figure><figcaption id="old"></figcaption><img id="left" alt="Original name"></figure>
<figure><figcaption id="new"></figcaption><img id="right" alt="Edited name"></figure></section>
<p><output id="time"></output></p>''')
    names_by_id={0:('Julian',9),1:('Ellen',11),2:('Sarah',12),3:('Thomas',8),4:('Khalid',15),
                 6:('Monika',11),7:('Katarina',13)}
    cases=[]
    for slot,name in NAMES:
        title,index=names_by_id[slot]
        key=f'{slot}-{name}'
        start,press=report['edits'][key]['stop']['pauses'][0]
        fn=f'speech{index}.png'
        cases.append([title,name,src(root/'trial'/fn),src(root/('edit'+key)/fn),press-start])
    parts.append('<script>const rows='+json.dumps(cases)+''';
const el=id=>document.getElementById(id),menu=el("choice");
for(const [who,name] of rows)menu.add(new Option(who+" → "+name));
function render(){
const [who,name,a,b,n]=rows[menu.selectedIndex];
el("old").textContent="Default · "+who;el("new").textContent="Edited · "+name;
el("left").src=a;el("right").src=b;
el("time").textContent="The first manual pause in Katarina’s exchange began "+n+" frames before the button press.";
}
menu.selectedIndex=rows.findIndex(r=>r[0]==="Ellen"&&r[1]==="WWWWWWWW");menu.onchange=render;render();
</script><h2 id="party">Party Funds</h2>
<p>The wallet uses ten pixels per digit. The last two examples check whether the game clears the old digits when the balance drops to zero.</p>''')
    for i in (0,9,10,11):
        fn=f'{7950+i*240}.png'
        parts.append(pair(f'{funds.VALUES[i]:,} aurums',funds.ROOT/'before'/fn,root/'after'/fn,'Sycamore'))
    parts.append('<h2>Where this trial stops</h2><section>'+panel('The next conversation',root/'trial/talk.png')
                 +panel('Back on the street',root/'trial/streetview.png')+'</section></html>')
    (root/'index.html').write_text('\n'.join(parts))


def stage(image,report):
    from pathlib import Path
    import os,tempfile
    check(r.sha(image)==report['sha256']==report['safety']['routing']['sha256']==SHA
          and report['safety']['saves']['reloads']==27 and report['spells']['count']==42
          and len(report['items'])==8 and len(report['edits'])==42 and report['sources']['records']==268
          and report['funds']['snapshots']==90,'Incomplete Catalpa evidence')
    path=r.WORK/'catalpa-hardware/RS3-Catalpa-ExHiROM.sfc'
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        with tempfile.TemporaryDirectory(dir=path.parent)as tmp:
            copy=Path(tmp)/path.name
            copy.write_bytes(image)
            check(copy.read_bytes()==image,'Changed bytes')
            os.link(copy,path)
    check(path.read_bytes()==image,'Conflicting private file')
    return path


if __name__=='__main__':
    import argparse,json
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__)
    task=parser.add_mutually_exclusive_group(required=True)
    task.add_argument('--capture',type=Path)
    task.add_argument('--recheck',type=Path)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    root=(args.capture or args.recheck).resolve()
    if args.capture:
        capture(root)
    result=verify(root)
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    image=(root/'test.sfc').read_bytes()
    m.wide.gallery(root/'spells',m.wide.CART.read_bytes(),image,candidate=SHA)
    gallery(root,result)
    if args.stage:
        print(stage(image,result))
