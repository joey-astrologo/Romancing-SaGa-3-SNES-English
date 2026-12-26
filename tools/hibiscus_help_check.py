"""Check government Help, overflows, exits and the combined English replays."""
from html import escape
import json
from PIL import ImageChops
from . import azalea_routes, hibiscus_check as panel, hibiscus_help_run as run, kalmia_probes
from .fennel_preview import STYLE,pic
from .remaster import check

h=run.h
t=run.t
r=h.r
pixel=panel.previous.pixels
NATIVE={0x951:(0xfc6a78,),0x952:(0xfc6a9d,0xfc6ad1),0x953:(0xfc6b1b,)}
CURSORS={0x910:'539290',0x916:'539969',0x937:'53B0AC',0x939:'53B0E8',0x93a:'539343'}
ZONE=(16,143,240,207)


def ink(image,page):
    got={(x,y)for y in range(143,207)for x in range(16,240)if image.getpixel((x,y))==(255,255,255)}
    wanted={(16+x,143+16*i+y)for i,line in enumerate(page)for x,y in h.batch.latin.compose(line,h.batch.FONT)[0]}
    check(got==wanted,'Wrong Help ink, possibly a missing line')


def lights(root,name,old,new):
    # An earlier control frame has the same two lights. Compare precisely,
    # including all of the overlapping menu text.
    ref=root/'phase'/(name[:-1]+'a')
    check((ref/'sha256.txt').read_text()==h.PARENT and
          (ref/'field.tsv').read_bytes()==(root/'control'/ref.name/'field.tsv').read_bytes()and
          old.tobytes()==pixel(ref/'t137900.png').tobytes(),'Different phase reference')
    expected=old.copy()
    earlier=pixel(ref/'t137899.png')
    for area in ((57,75,64,87),(193,75,200,87)):
        expected.paste(earlier.crop(area),area)
    check(sum(a!=b for a,b in zip(old.getdata(),new.getdata()))==76 and
          new.tobytes()==expected.tobytes(),'Unexpected light or menu difference')


def waits(rows,pcs):
    result=[]
    for pc in pcs:
        times=[int(row[0])for row in rows if row[5]==f'{pc:06X}']
        check(len(times)>=100 and times==list(range(times[0],times[-1]+1)),'Skipped or interrupted page')
        result.append((times[0],times[-1]))
    check(result[-1][-1]==137621 and (len(result)==1 or result[0][-1]==137341),'Ignored or early input')
    return result


def pair(root,info,name,route,key):
    paths=[root/side/name for side in ('control','trial')]
    plans=[run.plan(route,key,i)for i in (False,True)]
    (old,ctrl),(new,trial)=[panel.trace(p,sha,*plan)for p,sha,plan in zip(paths,(h.PARENT,h.SHA),plans)]
    k=h.CALLS[route.caller]
    cursor=136836 if k==0x951 else 137075
    check(old[cursor-t.SEAT][5]==CURSORS[route.caller],'Unexpected Help caller')
    check(all(ctrl[137075][a:a+len(data)]==data for a,data in t.ASSIST[route.mode].items()),'Wrong injected inputs')
    before=waits(old,NATIVE[k])
    after=waits(new,info['pauses'][k])
    # Throughout the translated wait the cursor changes bank. Outside it
    # only the old script return after drawing 913 may differ (32 09 10).
    end=info['events'][k][1]
    native_end=0xc00000+h.NATIVE[k][1]
    differences=[]
    for a,b in zip(old,new):
        check(a[:5]+a[7:13]==b[:5]+b[7:13],'Changed event, position, activity, depth, RNG, funds or clock')
        if a[14]!=b[14]:
            differences.append(int(a[0]))
        if a[5:7]!=b[5:7]:
            check(int(a[6],16)==native_end&65535 and int(b[6],16)==end&65535 and
                  ((int(a[1],16)==k and h.NATIVE[k][0]+0xc00000<=int(a[5],16)<native_end and
                    info['events'][k][0]<=int(b[5],16)<end) or
                   (a[1]=='913' and int(a[5],16)==native_end-3 and int(b[5],16)==end-3)),
                  'Unrelated cursor or return changed')
    check(differences==([]if k==0x952 else [137340,137341,137342]),'Unexpected tape difference')
    check(new[137623-t.SEAT][5]=='539B90','Missed government redraw')
    target={'money':'FC6B96','castle':'FC6C87'}.get(route.mode,'539290')
    check(new[137900-t.SEAT][5]==target and new[-1][7]==str(int(route.mode in ('money','castle'))),
          'Unexpected menu or advisor exit')
    tape,shots=plans[1]
    for tick in [*shots,len(tape)]:
        a,b=[pixel(p/f't{tick}.png')for p in paths]
        delta=ImageChops.difference(a,b)
        if tick in (137270,137540)or (tick==137075 and k==0x951):
            ink(b,h.PAGES[k][int(tick>137270)])
            delta.paste((0,0,0),ZONE)
        elif tick==137900 and route.mode in ('full1','full2'):
            lights(root,name,a,b)
            continue
        check(delta.getbbox()is None,'Changed surrounding pixels at '+name+' '+str(tick))
    return dict(name=name,event=f'{k:03X}',caller=f'{route.caller:03X}',source=h.RECORDS[k],
                original=before,english=after,destination=target,frames=len(new),screens=len(shots)+1)


def escape_cases(root):
    result=[]
    for name,route,tape,shots in run.bypasses():
        paths=[root/side/name for side in ('control','trial')]
        (old,_),(new,_)=[panel.trace(p,sha,tape,shots)for p,sha in zip(paths,(h.PARENT,h.SHA))]
        check(old==new and old[-1][7]=='0'and old[-1][5]=='5392A8' and
              not any(int(a[1],16)in h.PAGES for a in old),'B entered Help or changed the exit')
        if route.mode=='both':
            check(old[137075-t.SEAT][5]=='FC62ED','Unexpected maximum ratings route')
        for tick in [*shots,len(tape)]:
            a,b=[p/f't{tick}.png'for p in paths]
            check(a.read_bytes()==b.read_bytes(),'Changed bypass screenshot')
        result.append(dict(name=name,frames=len(new),screens=len(shots)+1))
    return result


def verify(root=h.ROOT):
    base=h.lobelia.read()
    info=h.event(base)
    check(h.build(base)==(root/'test.sfc').read_bytes()and r.sha((root/'test.sfc').read_bytes())==h.SHA,
          'Wrong trial')
    h.callers()
    before=azalea_routes.evidence(h.lobelia.FINAL/'safety/routing',h.PARENT)
    after=azalea_routes.evidence(root/'route',h.SHA)
    check(kalmia_probes.expected(before,info)==after,'Help marker or selector regression')
    samples=sum(len(v)for k,v in after.items()if k.endswith('.bin'))
    check(samples==473605 and len(after['selector/lookups.tsv'].splitlines())==3072,'Incomplete routing')
    cases=[pair(root,info,*case)for case in run.matrix()]
    exits=escape_cases(root)
    return dict(parent=h.PARENT,trial=h.SHA,cases=cases,escapes=exits,probes=samples,marks=len(info['marks']),
                events=info['events'],records=list(h.RECORDS.values()),
                **{k:sum(case[k]for case in cases+exits)for k in ('frames','screens')})


def joined(root=run.JOINED,*,reference=h.ROOT):
    from . import primrose
    image=primrose.read()
    check(image==primrose.build(),'Different joined build')
    data=verify(reference)
    tapes=[(name,*run.plan(route,key,True))for name,route,key in run.matrix()]
    tapes.extend((name,tape,shots)for name,_,tape,shots in run.bypasses())
    for name,tape,shots in tapes:
        path=root/name
        panel.trace(path,primrose.SHA,tape,shots)
        files=['field.tsv','core.json',*[f't{tick}.png'for tick in [*shots,len(tape)]]]
        for file in files:
            check((path/file).read_bytes()==(reference/'trial'/name/file).read_bytes(),
                  'Different joined trace or screenshot '+name+' '+file)
    return dict(sha256=primrose.SHA,assisted=len(tapes),frames=data['frames'],screens=data['screens'],
                records=data['records'])


def gallery(data,root=h.ROOT):
    check(data['trial']==h.SHA and len(data['cases'])==14,'Incomplete Help comparison')
    body=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Government Help</title><style>{STYLE}</style><main>
<small>ROMANCING SAGA 3 / LOANNE / SNES9X</small>
<h1>Government Help</h1>
<aside><strong>Three descriptions, six pages.</strong> The left side shows the Japanese Help in Lobelia. The right shows the Steam wording in the original window. Select an image to see the recording at its original size.</aside>
<p>The tests load Julian’s throne checkpoint with access flags set. Additional cases set funding, construction flags or maximum policy ratings. These are assisted visits.</p>
<nav><a href="#main">Main menu</a><a href="#military">Military</a><a href="#domestic">Domestic</a><a href="#branches">Other paths</a></nav>''']
    def shot(side,name,tick,title):
        return pic(root,root/side/(name+'-a')/f't{tick}.png',title)
    for n,title in (('main','Main menu'),('military','Military'),('domestic','Domestic')):
        route=run.ROUTES[n]
        k=h.CALLS[route.caller]
        row=next(x for x in data['cases']if x['name']==n+'-a')
        timing='Both versions wait twice.' if k==0x952 else (
            'Steam adds one pause. The Japanese page stays on the left while the English text advances.')
        body.append(f'<h2 id="{n}">{title}</h2><p>Event {k:03X} · Steam {h.RECORDS[k]} · {timing}</p>')
        for page,tick in enumerate((137270,137540),1):
            left=shot('control',n,tick,'Lobelia · '+('page '+str(page) if k==0x952 else 'single page'))
            right=shot('trial',n,tick,'English · page '+str(page)+' of 2')
            lines=h.PAGES[k][page-1]
            widths=' / '.join(str(h.batch.width(line))for line in lines)
            body.append(f'<section>{left}{right}</section><p>{escape(" ".join(lines))}<br>'
                        f'<small>Row widths in the 224-pixel field · {widths} px</small></p>')
        before,after=row['original'][0][0],row['english'][0][0]
        body.append(f'<p>The first wait begins on frame {before:,} in Japanese and {after:,} in English. '
                    'The final press on frame 137,620 reaches the status redraw at 137,623 in both builds.</p>')
    body.append('''<h2 id="branches">Other paths</h2><p>After one policy reaches its limit, either shortened Domestic menu still opens the same Help. The Military list also varies with funding and construction.</p>''')
    for choices in [(('full1','Population rating at maximum'),('full2','Industry rating at maximum')),
                    (('money','Funded Military list'),('castle','Castle Defense available'))]:
        body.append('<section>'+''.join(shot('trial',n,137075,label)for n,label in choices)+'</section>')
    body.append('''<p>Both A and B advance the pages. Eight additional checks cover backing out before selecting Help and the fully developed case. Their complete traces and screenshots match Lobelia.</p>
<details><summary>Two animated lights at frame 137,900</summary><p>After returning from either shortened list, 76 background pixels differ at this instant. Each light matches its appearance on the preceding Lobelia frame. Every other pixel matches the same frame, and the final screen agrees in full.</p>''')
    body.append('<section>'+shot('control','full1',137900,'Lobelia · 137,900')+
                shot('trial','full1',137900,'English · 137,900')+'</section>')
    body.append('<section>'+shot('phase','full1',137899,'Lobelia · 137,899, matching lights')+
                shot('trial','full1',138280,'After leaving the menu')+'</section></details>')
    body.append('<p><a href="results.json">Timing, source IDs and branch checks</a></p></main></html>')
    (root/'index.html').write_text('\n'.join(body))
    (root/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    return root/'index.html'


if __name__=='__main__':
    print(gallery(verify()))
