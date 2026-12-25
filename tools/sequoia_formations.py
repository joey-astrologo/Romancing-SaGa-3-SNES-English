"""Full field formation coverage on Sequoia and compatible later overlays."""
from concurrent.futures import ThreadPoolExecutor
from . import sequoia as s, redwood_formations as forms
from .remaster import check

r=s.r
ROOT=r.WORK/'sequoia-formations'
SHA='2cc8e0113d73c68d3b56ece7622e766b5b7cccc2e12652e75d6b6a25481e0e67'


def source():
    image=(s.FINAL/'test.sfc').read_bytes()
    check(r.sha(image)==s.COMBINED,'Expected Sequoia')
    return image


def edits(image):
    base=forms.source()
    changes=forms.edits(base)
    earlier=forms.pair.edits((forms.pair.skill.ROOT/'test.sfc').read_bytes())
    check(len(image)==len(base) and
          all(image[pos:pos+len(data)]==base[pos:pos+len(data)] for pos,data in changes)
          and all(image[pos:pos+len(data)]==data for pos,data in earlier)
          and image[0x2e630:0x2e790]==base[0x2e630:0x2e790]
          and image[0x3d0000:0x3d0140]==base[0x3d0000:0x3d0140]
          and image[0x17e5b8:0x17e5e4]==base[0x17e5b8:0x17e5e4],
          'Formation sites, labels, tables, or mirror changed')
    return changes


def apply(image):
    trial=s.redwood.yew.join(image,image,edits(image))
    if r.sha(image)==s.COMBINED:
        check(r.sha(trial)==SHA,'Unexpected Sequoia overlay')
    return trial


def check_overlay(image):
    # Reverse only this layer. Reapplying must restore the complete composition.
    base=forms.source()
    restore=[(p,base[p:p+len(d)]) for p,d in forms.edits(base)]
    before=s.redwood.yew.join(image,image,restore)
    check(apply(before)==image,'Missing formation layer or invalid checksum')
    return before


def capture(root,image):
    """Use Mesen to replay all party sizes plus the overlapping Skills route."""
    corrected(image)
    driver=forms.pair.skill.skill.d.names
    with ThreadPoolExecutor(2) as pool:
        jobs=[]
        for route in ('equipment','direct'):
            jobs.append(pool.submit(driver.capture,root/'skills'/route/'after',image,
                        driver.batteries()['roll4'],driver='hemlock_categories.lua'))
        for m,seed in forms.seeds().items():
            jobs.append(pool.submit(driver.capture,root/m/'trial',image,seed,driver='redwood_cycle.lua'))
        for m in forms.pair.INTERRUPTS:
            jobs.append(pool.submit(forms.pair.capture,root/m/'trial',image))
        for job in jobs:
            job.result()


def repair_edits(image):
    """Keep both two-person guards, using only one digit at D=$0900."""
    check_overlay(image)
    at=0x5da369
    check(image[at:at+9]==bytes.fromhex('afd8097e c90200 d0e5'),'Unexpected two-member digit check')
    # LDA $D8 / AND #$00FF / DEC / DEC / BNE Done, A16.
    return [(at,bytes.fromhex('a5d8 29ff00 3a 3a d0e5'))]


def repair(image):
    return s.redwood.yew.join(image,image,repair_edits(image))


FIXED='59c618d401012d4e80f9b6b6a6214a9f4e15258f8fba80302358c1ca3d1c59a4'


def corrected(image):
    at=0x5da369
    fixed=image[at:at+9]==bytes.fromhex('a5d8 29ff00 3a 3a d0e5')
    if fixed:
        old=s.redwood.yew.join(image,image,[(at,bytes.fromhex('afd8097e c90200 d0e5'))])
        check(repair(old)==image,'Mismatched count correction')
    else:
        check_overlay(image)
    return fixed


def probe(root,image):
    """Trace the actual two-member count after Equipment and Skills."""
    root.mkdir(parents=True,exist_ok=True)
    script=root/'observe.lua'
    script.write_text('''return function(root,hook,entry,read,word,fail,tick)
    for _,pc in ipairs({0xc2e71b,0x5da369,0xc2e71f}) do
        hook(pc,function()
            local dp=emu.getState()['cpu.d']
            entry('guard',string.format('%06X %04X %04X %02X %02X %04X %02X %02X %04X',
                pc,dp,word(dp+0xaa),read(dp+0xac),read(dp+0x4b),word(dp+0x7e),read(dp+0x80),
                read(0xf319),word(0x9d8)))
        end)
    end
    dofile([=['''+str(r.TEST/'hemlock_aliases.lua')+''']=])(root,hook,entry,read,word,fail,tick)
end
''')
    driver=forms.pair.skill.skill.d.names
    driver.capture(root/'equipment',image,driver.batteries()['roll4'],driver=str(script))


def guard(root,image):
    target=root/'equipment'
    check((target/'sha256.txt').read_text()==r.sha(image),'Wrong count probe')
    expected=[(f+delta,pc+' 0900 0122 FD 0A 010F 0C 02 6E02')
              for f in (2879,3073) for delta,pc in ((0,'C2E71B'),(1,'5DA369'),(1,'C2E71F'))]
    data=[(f,v)for f,k,v in r.read_trace(target) if k=='guard']
    check(data==expected,'The observed count or route changed')
    return data


def overlap(root,digest,fixed,*,compact_image=None,basil=False,thyme=False):
    if thyme:
        from . import thyme as combined,sage,dill,fennel,marjoram,oregano,parsley,rosemary,tarragon,coriander,chervil,sorrel,cumin
        check(not basil and fixed and compact_image is not None and
              digest in (combined.SHA,combined.TUNED,sage.SHA,dill.SHA,fennel.SHA,marjoram.SHA,oregano.SHA,parsley.SHA,rosemary.SHA,tarragon.SHA,coriander.SHA,chervil.SHA,sorrel.SHA,cumin.SHA) and digest==r.sha(compact_image) and not combined.CLOSER and
              all(compact_image[pc:pc+5]==bytes.fromhex('22a0d065ea') for pc in combined.menu.CALLS),
              'Expected the combined Thyme image with fixed Equipment signs')
    if basil:
        from . import basil as combined
        check(fixed and compact_image is not None and digest==combined.SHA==r.sha(compact_image),
              'Expected the combined Basil image with compact Equipment')
    result={}
    for route in ('equipment','direct'):
        a,b=[p/'skills'/route/'after' for p in (s.FINAL,root)]
        check((a/'sha256.txt').read_text()==s.COMBINED and (b/'sha256.txt').read_text()==digest,
              'Wrong Skills controls')
        traces=[r.read_trace(p) for p in (a,b)]
        old,new=traces
        compact=route=='equipment' and compact_image is not None
        if compact:
            from . import saffron_menu, saffron_trial
            if not (basil or thyme):
                check(digest==saffron_trial.DIGESTS['A']==r.sha(compact_image),'Wrong compact Equipment test')
            # Each atlas upload extends one blanking interval. Pin both
            # transfers and their end scanlines, including the restoration.
            for frame,line,clock,original,revised in [(1117,235,1060,'245 204','253 66'),
                                                       (1233,229,1006,'229 846','240 854')]:
                pos=old.index((frame,'beam','15 '+original))
                old[pos:pos+1]=[(frame,'dma',f'C5F4E0 {line} {clock} 4320 7E372C 04C0'),
                                (frame,'beam','15 '+revised)]
                check(new[pos:pos+2]==old[pos:pos+2],'Changed atlas transfer')
            pos=old.index((1117,'dma','C5F4A3 225 1228 79C0 7E2B28 0600'))
            old[pos]=(1117,'dma','C5F4A3 225 1230 79C0 7E2B28 0600')
        check(len(old)==len(new) and old[-1]==new[-1]==(3360,'done','3360'),'Missing Skills data')
        beam=[]
        for (f,k,v),(g,l,w) in zip(old,new):
            if k=='beam':
                beam.append(abs(int(v.split()[-1])-int(w.split()[-1])))
                v,w=v.rsplit(' ',1)[0],w.rsplit(' ',1)[0]
            check((f,k,v)==(g,l,w),'Changed Skills '+k+' at '+str(f))
        shots=[300,*range(720,3361,60)]
        headings=(2940,3120,3180) if fixed and route=='equipment' else ()
        for f in shots:
            data=bytearray((a/f'{f}.vram').read_bytes())
            if compact and f in (1140,1200):
                data,_=saffron_menu.video(bytes(data),compact_image)
            if f in headings:
                forms.pair.panel(data,0x4240,'Free For All',heading=True)
            check(len(data)==65536 and data==(b/f'{f}.vram').read_bytes(),'Skills VRAM '+str(f))
        same_files(a,b,{'.srm','.party','.bin'})
        if route=='equipment':
            for f in (1680,1740):
                s.skills.skill.screen(b,b,f)
                actor_phase(a,b,f)
            if fixed:
                for f in (2940,3120):
                    forms.pair.visible(a,b,f,(forms.pair.PREFIX+'Free For All',))
        else:
            for i in range(10):
                s.skills.skill.screen(a,b,1200+90*i,cursor=i)
        count=lambda kind:sum(k==kind for _,k,_ in new)
        check(count('state')==2681 and count('dma')==(787 if compact else 785 if route=='equipment'else 1175),
              'Incomplete Skills test')
        result[route]=dict(states=count('state'),dma=count('dma'),beam=len(beam),
                           max_beam_clocks=max(beam),snapshots=len(shots),corrected_frames=headings)
    return result


def same_files(a,b,extensions):
    def listing(p):
        return {x.name for x in p.iterdir() if x.suffix in extensions}
    names=listing(a)
    check(names and names==listing(b),'Missing recordings at '+str(b))
    for file in names:
        check((a/file).read_bytes()==(b/file).read_bytes(),'Unexpected change to '+str(b/file))


def verify(root,image,*,repeat_n3=None,repeat_one=None,repeat_n6=None,compact=False,basil=False,thyme=False):
    fixed=corrected(image)
    digest=r.sha(image)
    reference=forms.verify()
    for mode in reference:
        a,b=[p/mode/'trial'for p in (forms.ROOT/'final',root)]
        if mode=='one' and repeat_one is not None:
            saved,b=b,repeat_one
            suffix=(b'2250\tbeam\t128 225 892\n2250\tbeam\t15 241 222\n'
                    b'2251\tstate\t2902 3923 0053 0068 0128 35 08 01 FF 1F\n')
            trace=(b/'trace.tsv').read_bytes()
            check((saved/'sha256.txt').read_text()==digest and trace.endswith(b'2250\tdone\t2250\n')
                  and (saved/'trace.tsv').read_bytes()==trace+suffix,'Unexpected one-member recording tail')
            same_files(b,saved,{'.bin','.party','.vram','.oam','.palette','.srm','.dp'})
        if mode=='n6' and repeat_n6 is not None:
            saved,b=b,repeat_n6
            trace=(b/'trace.tsv').read_bytes()
            check((saved/'sha256.txt').read_text()==digest and trace.endswith(b'6750\tdone\t6750\n') and
                  (saved/'trace.tsv').read_bytes()==trace+
                  b'6750\tbeam\t128 225 894\n6750\tbeam\t15 240 810\n6751\tstate\t3503 5023 0055 0060 01D0 0B 37 06 01 0A\n',
                  'Unexpected six-member callback after stop')
            same_files(b,saved,{'.bin','.party','.vram','.oam','.palette','.srm','.dp'})
        if mode=='n3' and repeat_n3 is not None:
            # Require a complete second capture when a callback followed the stop marker.
            saved,b=b,repeat_n3
            check((saved/'sha256.txt').read_text()==digest and
                  (saved/'trace.tsv').read_bytes()==(b/'trace.tsv').read_bytes()+
                  b'3150\tbeam\t128 225 894\n3150\tbeam\t15 240 810\n3151\tstate\t3A02 5019 01D4 0060 01D0 0B 37 03 01 18\n',
                  'Unexpected ending after Formation stop')
            same_files(b,saved,{'.bin','.party','.vram','.oam','.palette','.srm','.dp'})
        check((b/'sha256.txt').read_text()==digest,'Mismatched cartridge')
        same_files(a,b,{'.bin','.party','.vram','.oam','.palette','.srm'})
        if fixed and mode in forms.pair.INTERRUPTS:
            reference[mode]['repair_delta']=fallback(a,b,mode)
        else:
            same_files(a,b,{'.dp','.tsv'})
    return dict(sha256=digest,corrected=fixed,formations=reference,
                skills=overlap(root,digest,fixed,compact_image=image if compact else None,basil=basil,thyme=thyme))


def actor_phase(a,b,f):
    """Match the animation pose to a captured frame in the control."""
    from PIL import Image
    def pixels(p,x):
        with Image.open(p/f'{x}.png') as im:
            return im.convert('RGB').tobytes()
    expected=pixels(b,f)
    check(any(pixels(a,x)==expected for x in (f,f-1,f+1,f-2,f+2,f-3,f+3)),
          'Unknown Skills screen at '+str(f))


def fallback(a,b,mode):
    # One exact interrupted address changes per route at the placement screen.
    expected={'normal':('1413-c2e77c.dp',44,42),'other':('1562-c2e77c.dp',224,222)}
    file,old,new=expected[mode]
    files=lambda p:{v.name for v in p.glob('*.dp')}
    check(files(a)==files(b) and file in files(a),'Missing direct page snapshots')
    for name in files(a):
        dp=bytearray((a/name).read_bytes())
        if name==file:
            check(dp[250]==old,'Unexpected interrupted PC')
            dp[250]=new
        check(dp==(b/name).read_bytes(),'Wrong direct page at '+name)
    left,right=[r.read_trace(p)for p in (a,b)]
    check(len(left)==len(right),'Wrong Formation trace')
    peak=0
    for (f,k,v),(g,l,w) in zip(left,right):
        if k=='beam':
            v,w=v.rsplit(' ',1)[0],w.rsplit(' ',1)[0]
        if k in ('staging','read-form','call-form'):
            i=10 if k=='read-form' else 8
            x,y=v.split(),w.split()
            peak=max(peak,abs(1364*(int(x[i])-int(y[i]))+int(x[i+1])-int(y[i+1])))
            v,w=x[:i]+x[i+2:],y[:i]+y[i+2:]
        check((f,k,v)==(g,l,w),f'Unexpected Formation {k} on {f}')
    check(peak<=24,'Unexpected timing change')
    return peak


def gallery(root=ROOT):
    import json
    before=apply(source())
    fixed=repair(before)
    check(r.sha(fixed)==FIXED,'Different corrected Sequoia build')
    data={}
    for name,rom,mode in [('stale',before,'joined'),('fixed',fixed,'fixed')]:
        data[name]=verify(root/mode,rom)
        data[name]['guard']=guard(root/'count'/name,rom)
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Formation after Equipment</title><style>
body{max-width:1080px;margin:auto;padding:3%;background:#112932;color:#fff6e1;font:17px/1.5 system-ui}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(400px,100%),1fr));gap:22px}
img{width:100%;image-rendering:pixelated}figure{margin:0}strong,a,small{color:#a9e6d2}
h1,h2{font:38px Georgia}h2{margin:1.5em 0 .4em;font-size:30px}p{max-width:78ch}
figcaption{margin:.8em 0}</style>
<main><small>SEQUOIA / FIELD MENU</small><h1>Formation after Equipment</h1>
<p>Katarina and Souffle visit Equipment, Skills and Spells before opening Formation.
Both runs start from the same save. The menu now reads the single byte that holds the party count,
so the entire caption stays in English after visiting the other screens.</p>''']
    for frame,title in [(2940,'Opening the formation list'),(3120,'Returning to the list'),
                        (3000,'Placing the party'),(1680,'Checking Skills after Equipment')]:
        page.append(f'<h2>{title}</h2><section>')
        for mode,label in [('joined','Before'),('fixed','After')]:
            path=f'{mode}/skills/equipment/after/{frame}.png'
            page.append(f'<figure><figcaption>{label}</figcaption><a href="{path}"><img src="{path}" alt="{title} · {label}"></a></figure>')
        page.append('</section>')
    page.append('''<p><a href="../redwood-formations/final/index.html">All formation sizes</a>
 · <a href="results.json">Paired checks</a></p></main></html>''')
    (root/'index.html').write_text(''.join(page))
    (root/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    return data
