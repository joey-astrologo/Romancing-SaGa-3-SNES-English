"""Use the two approved royal audience timers with the wide battle spell list."""
from concurrent.futures import ThreadPoolExecutor
from . import sycamore as s, sycamore_wide as wide, throne_julian as j
from .remaster import check

r=s.r
ROOT=r.WORK/'magnolia'


def combine(parent):
    chapter=j.combined(parent,earlier='B',julian='B')
    spells=wide.apply(parent)
    check(r.sha(chapter)==j.COMBINED['BB'] and r.sha(spells)==wide.SHA,'Wrong studies')
    areas=(*j.AREAS[:-1],(0x55545d,0x55545e),(0x5554d9,0x5554da),(0x556c00,0x556d00))
    patch=[(start,chapter[start:end])for start,end in areas]
    check(s.h.join(parent,parent,patch)==chapter,'Incomplete chapter')
    return s.h.join(spells,parent,patch)


SHA='26137bdabfa5645056d4bd136f07f16962dfa60d7e075fe9a99143f048318e2e'


def build():
    image=combine(s.guarded())
    check(r.sha(image)==SHA,'Wrong Magnolia')
    return image


def palace(root,image,*,candidate=SHA):
    check(r.sha(image)==candidate and (root/'test.sfc').read_bytes()==image,'Wrong palace replay')
    j.capture(root/'trial',image,'B',candidate=candidate,julian='B')
    for slot,name in j.EDITS:
        j.capture(root/f'edit-{name}',image,'B',candidate=candidate,julian='B',slot=slot,name=name,
                  checkpoint=root/'trial/address.bin')
    j.t.probes(root,image)


def earlier(root,image,*,candidate=SHA):
    from . import camp_widths
    check(r.sha(image)==candidate,'Wrong custom-name cartridge')
    s.h.h.larch.yew.ash.camp_spaces.capture(root/'camp',image)
    camp_widths.capture(root/'camp/widths',image,candidate=candidate)
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(s.selector.items.capture,root,'forest',image,i,follow=True) for i in range(8)]
        for job in jobs:
            job.result()
    s.clock.time.multiple(root/'B',image)
    s.clock.time.capture(root/'B/wide',image)


def campaign(root,image,*,candidate=SHA):
    # The full action matrix is captured separately by sycamore_wide.
    s.campaign(root,image,candidate=candidate,spell_checks=lambda *_:None)


def battle_items(root,image,*,candidate=SHA):
    cy=s.h.h.larch.yew.items.cypress
    repeats={}
    suffix=b'10149\tdone\t10149\n'
    for name,*_ in cy.battles():
        old=(root/name/'trace.tsv').read_bytes()
        if old.endswith(suffix):
            d=root/'rerun'/name
            check(old==(d/'trace.tsv').read_bytes()+suffix,'Changed item capture before stop')
            check((root/name/'image.sha256').read_text().strip()==candidate,'Wrong first attempt')
            for path in d.iterdir():
                if path.suffix in ('.bin','.srm','.state','.vram','.tsv') and path.name!='trace.tsv':
                    check((root/name/path.name).read_bytes()==path.read_bytes(),'Changed '+path.name)
            repeats[name]=d
    return cy.verify_battles(root,image,candidate=candidate,repeats=repeats)


def campaign_results(root,image,*,candidate=SHA):
    return dict(routes=s.verify_routes(root,image,candidate=candidate),
                items=battle_items(root,image,candidate=candidate))


def clock(root,image):
    from . import sycamore_saves as saves
    original=root/'B/wide'
    if not (root/'closed').exists():
        return s.compare_clock(root,image,observer=saves.ROOT/'repeat/wide')
    # The first recording logged one state after the stop request. Require
    # a fresh, complete replay and an exact match up to that request.
    corrected=root/'closed/wide'
    prior=(original/'trace.tsv').read_bytes()
    after=(corrected/'trace.tsv').read_bytes()
    check(prior==after+b'10201\tstate\t000C 0D1E 390D 0250 0128 0070 03 35 08\n',
          'Unexplained state after stop')
    for pattern in ('beam.tsv','*.vram','*.party','image.sha256','initial.srm'):
        for path in corrected.glob(pattern):
            check(path.read_bytes()==(original/path.name).read_bytes(),'Changed '+path.name)
    return s.compare_clock(root,image,wide=corrected,observer=saves.ROOT/'repeat/wide')


def capture(root):
    from . import magnolia_names as names, magnolia_guard as guard
    image=guard.protected(build())
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(image)
    palace(root,image,candidate=guard.FINAL)
    names.capture(root,image,candidate=guard.FINAL)
    earlier(root,image,candidate=guard.FINAL)
    campaign(root,image,candidate=guard.FINAL)
    s.menus(root,image,candidate=guard.FINAL)
    base=s.guarded()
    wide.capture(root/'live',base,image,candidate=guard.FINAL,workers=3,controls=wide.ROOT/'control')
    s.save_matrix(root,image)


def verify(root):
    from . import magnolia_names as names, magnolia_guard as guard,story_map
    base=s.guarded()
    image=guard.protected(combine(base))
    check(r.sha(image)==guard.FINAL and image==(root/'test.sfc').read_bytes(),'Wrong Magnolia input')
    report=dict(sha256=guard.FINAL,palace=j.verify_combined(root,base,candidate=guard.FINAL),long=names.verify(root,candidate=guard.FINAL),
                camp=s.check_camp(root,image),forest=wide.forest(root,candidate=guard.FINAL),
                clock=clock(root,image),spells=wide.spell_checks(root/'live',base,image,candidate=guard.FINAL))
    report.update(campaign_results(root,image,candidate=guard.FINAL),menus=s.menu_results(root,image,candidate=guard.FINAL),
                  safety=s.safety(root/'safety',image,audience='julian'))
    report['sources']=story_map.write(root,root/'extra',guard.FINAL,'Magnolia',throne=True,audience='julian')
    return report


def comparison(root):
    """Build the standalone name and timer comparison from actual replay frames."""
    import json
    from base64 import b64encode
    from . import magnolia_names as names
    from . import magnolia_guard as guard
    sha=r.sha((root/'test.sfc').read_bytes())
    check(sha in (SHA,guard.FINAL),'Unrecognized story build')
    v=names.verify(root,candidate=sha)
    spells='live' if sha==guard.FINAL else 'spells'
    def img(path):
        return 'data:image/png;base64,'+b64encode(path.read_bytes()).decode()
    first=j.ROOT/'evidence/B/control'
    lookups={0:('Julian',9),1:('Ellen',5),2:('Sarah',5),3:('Thomas',8),4:('Khalid',7)}
    images={str(i):img(root/f'trial/speech{i}.png')for i in range(5,11)}
    items=[]
    for key,row in sorted(v.items()):
        slot,name=key.split('-')
        old,i=lookups[int(slot)]
        items.append(dict(old=old,name=name,index=i,src=img(root/f'long/{key}/speech{i}.png'),
                          margin=row['margin']))
    page=['''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Magnolia · A word with Julian</title><style>
body{margin:auto;max-width:1100px;background:#101e26;color:#f6f2e8;font:17px/1.5 system-ui;padding:3vw}
a,small,output{color:#96e2d2}h1,h2,h3{font:2.1rem Georgia;color:#ffdfaa;margin:.7em 0 .25em}
h1{font-size:clamp(2.5rem,8vw,5rem);margin:.15em 0}h2{border-top:1px solid #43636d;padding-top:.8em}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,365px),1fr));gap:1.2em}
figure{margin:0}figcaption{margin:.5em 0}img{display:block;width:100%;image-rendering:pixelated}
nav{display:flex;gap:1em;flex-wrap:wrap;margin:1em 0}select,button{border:1px solid #78aaaf;background:#193744;color:#fff;font:inherit;padding:.45em;border-radius:.35em}
button{cursor:pointer}button[aria-pressed=true]{background:#ffdda4;color:#14252b}p{max-width:77ch}
</style><small>ROMANCING SAGA 3 &nbsp; / &nbsp; PRIVATE EMULATOR RECORDINGS</small>
<h1>A word with Julian</h1>
<nav><a href="#reply">The exchange</a><a href="#edits">Try the names</a><a href="#spells">Battle spells</a></nav>
<p>Monika thanks Khalid, Thomas and Julian after the battle. The lower box keeps two lines visible as Julian finishes his reply. These are full emulator frames, including the borders and background.</p>
<h2 id="reply">The royal audience</h2>
<nav><button data-i="7">Khalid · 3.00 s</button><button data-i="8">Thomas · 2.73 s</button>
<button data-i="9" aria-pressed="true">Julian · 1.87 s</button><button data-i="10">Julian · 1.27 s</button></nav>
<section><figure><figcaption>Earlier · Japanese dialogue</figcaption><img id="before" alt="Japanese speech"></figure>
<figure><figcaption>Magnolia · English</figcaption><img id="after" alt="Steam wording on the SFC"></figure></section>
<p>The timers hold for 180, 164, 112 and 76 frames. The next manual pause starts 23 frames before the recorded button press with default names. <a href="../throne-julian/tempo/index.html">Watch the timing comparison</a>.</p>
<h2 id="edits">Does an edited name affect the next input?</h2>
<label>Assisted name <select id="which"></select></label>
<section><figure><figcaption id="original"></figcaption><img id="stock" alt="Default name"></figure>
<figure><figcaption id="changed"></figcaption><img id="custom" alt="Edited name"></figure></section>
<p><output id="note"></output></p>
<p>These 17 tests restore the same checkpoint and set one name and player slot. All four holds finish and the game advances one frame after the scheduled press. The shortest margin is 17 frames with eight W’s for Sarah.</p>
<h2 id="spells">42 spells in Thomas’s first command slot</h2>
<p>Squall occurs naturally. The other 41 names use temporary list substitutions. The wider commands are checked at opening and zero MP as well as in assisted casts. <a href="spells/index.html">Browse all 42</a>.</p>''']
    for k in ('be','b0'):
        page.append('<section>')
        for side,label in (('control','Sycamore'),('trial','Magnolia')):
            path=root/spells/side/'assisted'/k/'speech.png'
            title='Hypergravity' if k=='be' else 'Dragon’s Descent'
            page.append(f'<figure><figcaption>{label} · {title}</figcaption><img loading="lazy" alt="{title}" src="{img(path)}"></figure>')
        page.append('</section>')
    old={str(i):img((first if i>8 else s.ROOT/'guard/control')/f'speech{i}.png') for i in range(7,11)}
    page.append('<script>const [before,after,names]='+json.dumps([old,images,items])+';')
    page.append('''
const el=id=>document.getElementById(id);
const buttons=document.querySelectorAll('button[data-i]');
function show(i){
 el('before').src=before[i];el('after').src=after[i];
 for(const b of buttons)b.setAttribute('aria-pressed',String(b.dataset.i===i));
}
function change(){
 const row=names[el('which').selectedIndex];
 el('stock').src=after[row.index];el('custom').src=row.src;
 el('original').textContent='Default · '+row.old;el('changed').textContent='Edited · '+row.name;
 el('note').textContent='The next window was ready '+row.margin+' frames before the button press.';
}
for(const b of buttons)b.onclick=()=>show(b.dataset.i);
for(const row of names)el('which').add(new Option(row.old+' → '+row.name));
el('which').onchange=change;el('which').selectedIndex=names.findIndex(row=>row.old==='Julian'&&row.name==='WWWWWWWW');
show('9');change();
</script></html>''')
    html='\n'.join(page).replace('href="spells/',f'href="{spells}/')
    if sha==guard.FINAL:
        html=html.replace('</nav>', '</nav><p><a href="../../story-map/magnolia/index.html">Story coverage</a> · '
                          '<a href="../../../docs/magnolia.md">Rebuild and checks</a> · '
                          '<a href="results.json">Recorded evidence</a></p>',1)
    import os
    for target,file in (('../throne-julian/tempo/index.html',j.ROOT/'tempo/index.html'),
                        ('../../story-map/magnolia/index.html',r.WORK/'story-map/magnolia/index.html'),
                        ('../../../docs/magnolia.md',r.ROOT/'docs/magnolia.md')):
        html=html.replace('href="'+target+'"','href="'+os.path.relpath(file,root)+'"')
    (root/'index.html').write_text(html)


def stage(image,report):
    import os,tempfile
    from pathlib import Path
    from . import magnolia_guard as guard
    check(r.sha(image)==report['sha256']==report['safety']['routing']['sha256']==guard.FINAL
          and report['safety']['saves']['reloads']==27 and report['spells']['count']==42
          and len(report['items'])==8 and len(report['long'])==17 and report['sources']['records']==257,
          'Incomplete Magnolia evidence')
    path=r.WORK/'magnolia-hardware/RS3-Magnolia-ExHiROM.sfc'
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
    if args.capture:
        wide.gallery(root/'live',wide.CART.read_bytes(),(root/'test.sfc').read_bytes(),candidate=result['sha256'])
    comparison(root)
    if args.stage:
        print(stage((root/'test.sfc').read_bytes(),result))
