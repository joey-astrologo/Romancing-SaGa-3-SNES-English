"""Run the approved Save clock and extended B59 on the revised Hawthorn selector."""
from concurrent.futures import ThreadPoolExecutor
from . import hawthorn as h, hawthorn_selector as selector, laurel_clock as clock, throne_follow as scene
from .remaster import check

r=h.r
ROOT=r.WORK/'sycamore'
thanks=scene.t


def merged():
    parent=h.build()[1]
    fixed=selector.apply(parent)
    old,a,b=clock.images()
    check(r.sha(a)==clock.time.SHA and r.sha(b)==clock.SHA,'Changed minute studies')
    def minutes(cart):
        return h.join(h.join(cart,old,clock.time.edits(old)),a,clock.edits(a))
    original=thanks.SOURCE.read_bytes()
    start=thanks.build(original)
    full=scene.build(start)
    check(r.sha(start)==thanks.SHA and r.sha(full)==scene.SHA,'Changed palace studies')
    def overlay(cart):
        out=bytearray(cart)
        h.h.larch.juniper_merge.overlay(out,original,start,thanks.AREAS)
        h.h.larch.juniper_merge.overlay(out,start,full,scene.AREAS)
        return h.h.larch.yew.ash.pine.join.banner.checksum(out)
    image=overlay(minutes(fixed))
    check(minutes(overlay(fixed))==image,'Clock conflicts with dialogue')
    return image


SHA='57f66300da8915457b67f86c8165714931004334998433011382e14f4b511818'


def capture(root,image,*,candidate=SHA):
    from . import camp_widths
    check(r.sha(image)==candidate,'Wrong private candidate')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(image)
    def story():
        import shutil
        shutil.copytree(scene.ROOT/'evidence/control',root/'control')
        scene.capture(root/'trial',image,candidate=candidate)
        for slot,name in scene.EDITS:
            scene.capture(root/f'edit{slot}-{name}',image,candidate=candidate,
                          checkpoint=root/'trial/address.bin',slot=slot,name=name)
    def save():
        clock.time.multiple(root/'B',image)
        clock.time.capture(root/'B/wide',image)
    def other():
        h.h.larch.yew.ash.camp_spaces.capture(root/'camp',image)
        camp_widths.capture(root/'camp/widths',image,candidate=candidate)
    with ThreadPoolExecutor(5)as pool:
        jobs=[pool.submit(story),pool.submit(save),pool.submit(other),pool.submit(thanks.probes,root,image)]
        jobs.extend(pool.submit(selector.items.capture,root,'forest',image,i,follow=True)for i in range(8))
        for job in jobs:
            job.result()


def compare_clock(root,image,*,wide=None,observer=None):
    from . import sycamore_saves as saves
    d=root/'B'
    reference=clock.ROOT/'B'
    sha=r.sha(image)
    for part in ('slots','load'):
        left,right=reference/part,d/part
        for folder,want in ((left,clock.SHA),(right,sha)):
            check((folder/'image.sha256').read_text().strip()==want,'Wrong clock capture')
        files=[p for p in left.iterdir()if p.suffix in ('.png','.srm','.bin','.json','.state','.vram','.party','.tsv')]
        check(len(files)>4,'Missing clock comparison')
        for file in files:
            check(file.read_bytes()==(right/file.name).read_bytes(),'Changed save evidence '+part+'/'+file.name)
    options={'frames':saves.ROOT/'repeat/wide'} if sha==PUNCT else {}
    if observer is not None:
        options['frames']=observer
    wide=wide or d/'wide'
    phases=saves.verify_phases(reference/'wide',wide,candidate=sha,**options)
    clock._read(image,d/'slots/all.png',{i:2 for i in range(4)},True)
    clock._read(image,d/'load/load.png',{i:2 for i in (1,2,3)},True)
    clock._read(image,wide/'9510.png',{0:0,1:59,2:0,3:9},True)
    return dict(loads=1,minutes=[0,1,2,9,59],phases=phases)


def story(root,image,*,candidate=SHA):
    base=scene.SOURCE.read_bytes()
    check(r.sha(base)==scene.PARENT and r.sha(image)==candidate and image==(root/'test.sfc').read_bytes(),
          'Changed audience inputs')
    return dict(dialogue=scene.verify_pair(root,base,candidate=candidate),
                names=scene.verify_edits(root,base,candidate=candidate),
                probes=scene.verify_probes(root,base,image))


def check_camp(root,image):
    from . import camp_widths
    camp=h.laurel.spelling
    details={}
    for hero,text in camp.camp.camp.WALKS:
        d=root/'camp'/hero/text
        details[hero+'/'+text]=camp.compare(camp.CART.parent/'camp'/hero/text,d,hero!='monika',r.sha(image))
    return dict(routes=details,joins=camp_widths.verify(root/'camp/widths',image,candidate=r.sha(image),
                                                     controls=root/'camp')['gaps'])


def save_matrix(root,image):
    ash=h.h.larch.yew.ash
    parts=ash.pine.join.elm.builds()
    ash.pine.join.compatibility(root/'safety',*parts[:2],image)


def keyboard(image):
    """Do the 55 prefix work only for the audience, retaining prior clear timing."""
    check(r.sha(image)==SHA and
          image[0x542432:0x542440]==bytes.fromhex('a22400 9e3fd3 ca ca 10f9 5c806155')
          and image[0x556a40:0x556a80]==image[0x156a40:0x156a80],'Changed clear handler')
    # The bank is still in A. Clear two more words outside the loop.
    # On other paths the displaced comparison and branches restore
    # the old carry and the time spent before RTL. The audience uses
    # the existing guarded lookup with the partial letter of "and".
    stub=bytes.fromhex('9c63d3 9c61d3 a22000 9e3fd3 ca ca 10f9 c95500 f009 '
                       'c95300 8000 8000 ea 6b 4c8061')
    return h.join(image,image,[(0x542432,bytes.fromhex('5c406a55')),(0x556a40,stub)])


FIX='25ea142140ff2e7c587f79a4e6f7e3ceee74b82df17683a30399cd3f8af02f93'


def build():
    image=keyboard(merged())
    check(r.sha(image)==FIX,'Changed Sycamore cartridge')
    return image


def punctuation(image):
    """Only a first-depth expansion in bank 55 can require new punctuation."""
    check(r.sha(image)==FIX and image[0x542300:0x542315]==bytes.fromhex(
          'a57729ff00c90100d02dad1fd529ff00c95300d022') and
          image[0x542337:0x54233b]==bytes.fromhex('5c006155') and
          image[0x542343:0x542356]==bytes(19) and
          image[0x2f87c0:0x2f87ca]==bytes.fromhex('a57729ff00c90200d02a') and
          image[0x2f87f4:0x2f87f8]==bytes.fromhex('5c1ca3c6') and
          image[0x6a31c:0x6a320]==bytes.fromhex('a578c57b'),'Unexpected punctuation path')
    # EF:87C0 tests depth two and therefore returns immediately at
    # depth one. Match its time to C6:A31C, which reloads A and flags.
    code=bytes.fromhex('c95500 f00a 8000 8000 8000 5c1ca3c6 5c006155')
    return h.join(image,image,[(0x542314,b'\x2e'),(0x542337,bytes.fromhex('5cc087ef')),(0x542343,code)])


PUNCT='5b5ee6d33ad9968c3b80b0f3924932252f1a923c6c08ded66ac8d5d37ab681e7'


def safety(root,image,*,audience=True):
    from . import sycamore_saves as saves
    ash=h.h.larch.yew.ash
    join=ash.pine.join
    elm=join.elm
    row,parent,source,_,expanded=elm.builds()
    info=ash.pine.army.compile_events(join.skills.CART.read_bytes())
    cmd=elm.command_preview.builds()[1][1]
    routing=join.juniper_merge.verify_routing(root/'routing',row,image,
        elm=elm.camp.compile_events(source),arrival=join.banner.tavern_84c.compile_events(expanded),
        orders=info,radom=True,loanne=True,larch=True,caldawing=True,throne=True,audience=audience)
    return dict(boot=elm.check_boot(root,image,r.WORK/'juniper2/matrix'),routing=routing,
                saves=saves.verify(root,parent,(row[0],image),cmd,elm.VERSIONS,candidate=r.sha(image)),
                player=elm.player_check.verify(root,image,version=elm.VERSIONS[1]))


def campaign(root,image,*,candidate=PUNCT,spell_checks=h.extra):
    from . import story_map
    check(r.sha(image)==candidate,'Unknown story cartridge')
    def battles():
        cy=h.h.larch.yew.items.cypress
        for name,index,script,_ in cy.battles():
            cy.join.skills.creation_cedar.capture(root/name,image,index,driver=script)
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(h.h.campaign,root/'routes',image,candidate=candidate,spell_checks=spell_checks),
              pool.submit(story_map.record,root/'extra',image),pool.submit(battles)]
        for job in jobs:
            job.result()


def guarded():
    image=punctuation(build())
    check(r.sha(image)==PUNCT,'Wrong audience build')
    return image


def verify_routes(root,image,*,candidate=PUNCT):
    d=root/'routes'
    check(r.sha(image)==candidate and (d/'test.sfc').read_bytes()==image,'Wrong route candidate')
    report=dict(army=h.laurel.spelling.army(d/'trial',candidate),
                campaign=h.h.enemy.verify_pair(d,candidate=candidate),
                reading=h.h.enemy.slow_pair(d/'slow',candidate=candidate),
                palace=h.h.reunion(d,candidate=candidate))
    heroes=(*h.h.enemy.HEROES,'thomas/trial')
    from . import beech
    profile=None
    if candidate in beech.compact_profiles():
        profile=lambda left,right,actor:beech.age_panel(left,right,actor,image,candidate=candidate)
    report['forest']={hero.split('/')[0]:h.laurel.spelling.compare(h.laurel.spelling.CART.parent/hero,
                      d/hero,hero not in ('julian','monika'),candidate,age_check=profile) for hero in heroes}
    return report


def focused(root):
    image=guarded()
    report=story(root,image,candidate=PUNCT)
    report.update(sha256=PUNCT,camp=check_camp(root,image),forest=h.laurel.encounters(root,PUNCT),
                  clock=compare_clock(root,image))
    return report


def menus(root,image,*,candidate=PUNCT):
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(selector.menu,root/'menus',image,mode,candidate=candidate)
              for mode in h.levels.MODES]
        for job in jobs:
            job.result()


def menu_results(root,image,*,candidate=PUNCT):
    return {mode:selector.verify_menu(root/'menus',image,mode,candidate=candidate)
            for mode in h.levels.MODES}


def verify(root):
    from . import story_map
    report=focused(root)
    image=(root/'test.sfc').read_bytes()
    report.update(routes=verify_routes(root,image),
                  magic=h.spells(root/'routes',candidate=PUNCT),
                  items=h.h.larch.yew.items.cypress.verify_battles(root,image,candidate=PUNCT),
                  menus=menu_results(root,image),safety=safety(root/'safety',image))
    report['sources']=story_map.write(root,root/'extra',PUNCT,'Sycamore',throne=True,audience=True)
    return report


def gallery(root,report):
    import json,os
    from html import escape
    check(report['sha256']==report['safety']['routing']['sha256']==PUNCT and
          report['safety']['saves']['reloads']==27 and report['dialogue']['boss']==6684 and
          report['magic']['commands']==36 and report['sources']['records']==254,'Incomplete Sycamore checks')
    page=['''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Sycamore · A royal audience</title>
<style>
body{margin:auto;max-width:1110px;padding:3vw;background:#0c2028;color:#edf0e8;font:17px/1.5 system-ui}
h1,h2,summary,em{font:2.2rem Georgia;color:#ffda97}h1{font-size:clamp(3rem,9vw,6rem);margin:.15em 0}
h2{margin:1.3em 0 .35em;padding-top:.65em;border-top:1px solid #426067}summary{cursor:pointer;font-size:1.4rem}
nav{display:flex;gap:1.2em;flex-wrap:wrap}a,small{color:#90ddc7;text-underline-offset:4px}p{max-width:76ch}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr));gap:1em;margin:1.3em 0}
figure{margin:0}figcaption{margin:.45em 0}img{width:100%;display:block;image-rendering:pixelated}code{overflow-wrap:anywhere}
</style><small>ROMANCING SAGA 3 &nbsp; / &nbsp; PRIVATE 8 MiB TEST</small><h1>Sycamore</h1>
<nav><a href="#names">Names</a><a href="#audience">The audience</a><a href="#clock">Save and Load</a>
<a href="#checks">Checks</a><a href="../../story-map/sycamore/index.html">Explore the script</a></nav>
<h2 id="names">Mikhail thanks the party</h2>
<p>All four lines start in the same column. The last name is read from the party. The space after “and” stays five pixels wide. Select any picture for the original emulator capture.</p>''']
    def pair(a,b,x,y):
        page.append('<section>')
        for path,title in ((a,x),(b,y)):
            check(path.is_file(),'Missing screen '+str(path))
            source=escape(os.path.relpath(path,root))
            page.append(f'<figure><figcaption>{escape(title)}</figcaption><a href="{source}">'
                        f'<img loading="lazy" alt="{escape(title)}" src="{source}"></a></figure>')
        page.append('</section>')
    pair(root/'trial/speech5.png',root/'edit2-WWWWWWWW/speech5.png','Default · Sarah','Assisted name change · eight W’s')
    pair(root/'edit2-I/speech5.png',root/'edit2-Luna/speech5.png','Assisted · I','Assisted · Luna')
    page.append('''<h2 id="audience">After the throne fight</h2>
<p>Ten more Steam records bring the scene through Monika’s exchanges with Khalid and Thomas. The automatic windows here still use the original timer settings. <a href="../../throne-pace/index.html">Compare the slower trial</a>.</p>''')
    for i in range(9):
        before=thanks.ROOT/'evidence' if i<7 else root
        pair(before/f'control/speech{i}.png',root/f'trial/speech{i}.png',
             'Before · Japanese dialogue',f'Sycamore · {i+1} of 9')
    page.append('''<h2 id="clock">Two digits for minutes</h2>
<p>The hour keeps its natural length. The minutes now stay in the same columns from 00 to 59. The last comparison uses assisted boundary values. The separator blinks.</p>''')
    for sub,title in [('slots/all.png','Save'),('load/load.png','Load'),('wide/9510.png','Clock boundaries')]:
        old=clock.time.ROOT/('wide/fixed' if sub.startswith('wide/') else 'fixed')
        pair(old/sub.removeprefix('wide/'),root/'B'/sub,'Earlier trial · '+title,'Sycamore · '+title)
    page.append('''<h2 id="checks">What the replays covered</h2>
<p>All six custom-name routes and 238 screens passed. Eight Inventory runs matched Laurel for 54,517 frames, including enemy movement after the menu closed. Three cores passed nine writes, 27 reloads and six name imports.</p>
<p>The throne fight matched all 6,684 recorded pictures. The earlier investigation of three temporary memory values remains open. This test has 36 of 42 spell commands in Thomas’s first position. Other routes, parts of the menus and business still have Japanese text.</p>
<nav><a href="results.json">Test results</a><a href="../../../docs/sycamore.md">Notes and rebuild</a>
<a href="../../hawthorn/actor/index.html">Earlier gallery</a></nav>''')
    page.append(f'<p><code>{PUNCT}</code></p></html>')
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    (root/'index.html').write_text('\n'.join(page))


def stage(image,report):
    from pathlib import Path
    import tempfile,os
    check(r.sha(image)==report['sha256']==report['safety']['routing']['sha256']==PUNCT and
          report['safety']['saves']['reloads']==27,'Expected verified Sycamore')
    target=r.WORK/'sycamore-hardware/RS3-Sycamore-ExHiROM.sfc'
    target.parent.mkdir(exist_ok=True)
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
            path=Path(tmp)/target.name
            path.write_bytes(image)
            check(path.read_bytes()==image,'Cartridge write failed')
            os.link(path,target)
    check(target.read_bytes()==image,'Existing hardware file differs')
    return target


if __name__=='__main__':
    import argparse
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__)
    task=parser.add_mutually_exclusive_group(required=True)
    task.add_argument('--capture',type=Path)
    task.add_argument('--recheck',type=Path)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    folder=(args.capture or args.recheck).resolve()
    if args.capture:
        cart=guarded()
        capture(folder,cart,candidate=PUNCT)
        campaign(folder,cart)
        menus(folder,cart)
        save_matrix(folder,cart)
    result=verify(folder)
    gallery(folder,result)
    if args.stage:
        print(stage((folder/'test.sfc').read_bytes(),result))
