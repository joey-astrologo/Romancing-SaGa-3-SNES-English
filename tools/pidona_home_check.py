"""Paired controller recordings for the Pidona doorman."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from . import pidona_home as home,pidona_home_run as play
from .remaster import check
v,r,q=home.v,home.r,play.q
ROOT=play.ROOT/'speaker'
NAMES=('I','W','Li','WW','Luna','Thomas','WWWWWWWW')
CASES=('ordinary','away','skip','other','pair',*(mode+'-'+name for mode in ('ordinary','away')for name in NAMES))


def edit(key):
    if '-'in key:
        return 'f000=03,f300='+home.name_entry.encode(key.split('-')[1].ljust(8)).hex()
    return {'skip':'f483=0c','other':'f300='+home.name_entry.encode('Luna    ').hex(),
            'pair':'f319=01'}.get(key,'')


def replay(root,base,trial):
    check(home.build(base)==trial,'Different doorman cart')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    with ThreadPoolExecutor(4) as pool:
        jobs={pool.submit(v.panels.route,root/'thomas',trial):'Thomas',
              pool.submit(q.pair,root/'clue',trial):'Clue',
              pool.submit(q.p.probes,root,trial):'Dispatch'}
        for side,cart in [('control',base),('trial',trial)]:
            play.capture(root/side/'ordinary',cart)
            checkpoint=root/side/'ordinary/approach.bin'
            for key in CASES[1:]:
                route='away' if key.startswith('away')else'ordinary'
                jobs[pool.submit(play.capture,root/side/key,cart,route,checkpoint,edit(key))]=side+'/'+key
        for job in as_completed(jobs):
            print(jobs[job],job.exception()or 'ok',flush=True)
        for job in jobs:
            job.result()


SHA='0b84670ea0e082ff60bdd1e3a48ed9fb2f486c38cb22b6a38cf6c6846672a2c0'
PINS=('27a219148d5bc93c42c1c2a36722f2c42a05e9c3af4ce8fb7bdbbaf4f960e71b',
      '1134547dfc92687038bac8e6a94185d3ba7d1cd95b01e58836853edcfb0254cf')
CLUE={'cold':'7a1510f51b5ee7e8f378e00d08e834578b3c19f86944eb6d05746c70eb196260',
      'clue':'25421af1c6a1ee5f931db48435f8e9f11732f9910a9eb44b57ccd06b3d221a9d',
      'nosale':'a3ca960e40b440760314694046fbf2d928dac53887f14deb6e299346b4455d2c',
      'nohint':'0dfcba797e69af4664a6871ba409995682223c07ec0c130871d62581e6d3a714'}


def routing(root,base,trial,info,*,reference=v.FINAL):
    for d,im in ((reference,base),(root,trial)):
        for part in ('selector','markers53'):
            check((d/part/'sha256.txt').read_text().strip()==r.sha(im),'Different probe')
    slots=(reference/'selector/lookups.tsv').read_text().splitlines()
    check(len(slots)==3072 and slots[0x532:0x534]==['532\tFB\t68D1\t6924\t1','533\tFB\t6924\t6947\t1'],
          'Different native doorway')
    slots[0x533]='533\t53\t43A9\t4400\t1'
    check(slots==(root/'selector/lookups.tsv').read_text().splitlines(),'Wrong home directory')
    bits=bytearray((reference/'markers53/routes.bin').read_bytes())
    for pc in info['marks']:
        i=pc-0x530000+1
        check(bits[i]==48,'Overlapping marker')
        bits[i]=49
    check(len(bits)==229379 and len(info['marks'])==50 and (root/'markers53/routes.bin').read_bytes()==bits,
          'Unexpected marker change')
    return len(bits)


def ink(folder,key):
    from PIL import Image
    from . import latin
    actor=key.split('-')[-1] if '-'in key else 'Thomas'
    last=65686 if key.startswith('away') else 65700
    windows=(*home.PAGES[65659],home.PAGES[last][0])
    for t,page in zip((28480,28590,28710),windows):
        with Image.open(folder/f't{t}.png')as im:
            check(im.size==(256,224),'Different resolution')
            img=im.convert('RGB')
            got={(x,y)for x in range(144)for y in range(48) if img.getpixel((80+x,79+y))==(255,255,255)}
            expected={(x,y+16*k)for k,line in enumerate(page)
                      for x,y in latin.compose(line.replace('Thomas',actor),home.a.batch.FONT)[0]}
            check(got==expected,'Wrong lettering '+key+' '+str(t))
    return len(windows)


def traces(a,b,count):
    left,right=[(d/'field.tsv').read_bytes().splitlines()for d in (a,b)]
    check(count==len(left)==len(right),'Missing frames '+str(b))
    for x,y in zip(left,right):
        if x==y:
            continue
        before,after=x.split(),y.split()
        # D51B can change when the Japanese plural helper is unnecessary.
        # Compare movement, event activity, money/flags and controller inputs.
        check(len(before)==len(after)==15 and
              all(before[k]==after[k]for k in (0,2,3,4,7,10,11,13,14)),'Changed field state '+str(b))
    return left,right


def compare(root,base,trial):
    for side,cart,pin in zip(('control','trial'),(base,trial),PINS):
        d=root/side
        check(r.sha(b''.join((d/k/'field.tsv').read_bytes()for k in CASES))==pin,'Changed door input or memory')
        check(r.sha((d/'ordinary/approach.bin').read_bytes())=='7104fc35706b9861587fdd47e7cb03ab10c237db95b0ec3e0ea225f48a97aff5',
              'Different arrival')
        for key in CASES:
            check((d/key/'sha256.txt').read_text().strip()==r.sha(cart),'Unexpected door trial')
    windows=0
    for key in CASES:
        a,b=root/'control'/key,root/'trial'/key
        n=29157 if key=='ordinary' else 973
        left,right=traces(a,b,n)
        changed={t for t in play.SHOTS if (t>play.ENTRY or n==29157)and
                 (a/f't{t}.png').read_bytes()!=(b/f't{t}.png').read_bytes()}
        check(changed==(set()if key=='skip'else {28480,28590,28710}),'Changed doorway '+key)
        if key=='skip':
            check(left==right,'Thomas gate changed')
            continue
        windows+=ink(b,key)
        for t,pc in zip((28489,28600,28720),('534290','5342E0','534339'if key.startswith('away')else'5343F6')):
            i=t-29157-1
            check(right[i].split()[5].decode()==pc and
                  left[i].split()[14]==right[i].split()[14]!=b'None'and
                  right[i+4].split()[5].decode()!=pc,'Lost press '+key)
    from PIL import Image
    for first in ('ordinary','away'):
        for t in (28590,28710):
            with Image.open(root/'trial'/first/f't{t}.png')as stock,Image.open(
                    root/'trial'/(first+'-Thomas')/f't{t}.png')as typed:
                x,y=stock.convert('RGB'),typed.convert('RGB')
                delta={(u,v)for u in range(256)for v in range(224)if x.getpixel((u,v))!=y.getpixel((u,v))}
                # The last pause arrow blinks at the right margin.
                arrow={(216+i,114+j)for j in range(4)for i in range(j,7-j)} | {(224-j,114+j)for j in range(1,5)}
                check(delta==(arrow if first=='away' and t==28710 else set()),'Different typed Thomas')
    return dict(cases=len(CASES),windows=windows,presses=windows)


def routes(root,trial,*,reference=v.FINAL/'route',trace=v.TRACE):
    a,b=reference,root/'thomas'
    files={f.name for f in a.iterdir()}
    check(files=={f.name for f in b.iterdir()} and sum(f.endswith('.png')for f in files)==68 and
          (b/'sha256.txt').read_text().strip()==r.sha(trial) and r.sha((b/'field.tsv').read_bytes())==trace and
          all((a/f).read_bytes()==(b/f).read_bytes()for f in files-{'sha256.txt'}),'Changed Thomas route')
    runs=pictures=0
    for mode in q.MODES:
        a,b=v.FINAL/'clue/edit'/mode,root/'clue'/mode
        from . import dill_storm,fennel_input
        from unittest.mock import patch
        buttons=q.keys
        bedroom=fennel_input.town(trial)
        def scheduled(tick,old,kind):
            if 2610<=tick<=2673:
                return dill_storm.button(tick-1)
            return bedroom.get(tick-1,buttons(tick,old,kind))
        with patch.object(q,'keys',scheduled):
            q.read(b,r.sha(trial),mode,True)
        traces(a,b,34700 if mode=='cold'else 5543)
        check(r.sha((b/'field.tsv').read_bytes())==CLUE[mode] and
              (a/'progress.tsv').read_bytes()==(b/'progress.tsv').read_bytes(),'Changed quest flags or timing')
        for shot in a.glob('*.png'):
            check(shot.read_bytes()==(b/shot.name).read_bytes(),'Different quest screen')
            pictures+=1
        runs+=1
    return dict(thomas=137415,pictures=68,clue=runs,quest_pictures=pictures)


def verify(root=ROOT):
    from . import pidona_home_cpu as cpu,parsley_dialogue_check as gate
    base=v.read()
    trial=home.build(base)
    check(r.sha(trial)==SHA and (root/'test.sfc').read_bytes()==trial,'Different home image')
    return dict(sha256=SHA,parent=v.SHA,cpu=cpu.verify(root/'cpu',base,trial),
                switches=gate.verify_probe(root/'command',trial,inn=True,home=True),
                markers=routing(root,base,trial,home.event(base)),doors=compare(root,base,trial),routes=routes(root,trial))


def gallery(report,root=ROOT):
    import json
    from .fennel_preview import STYLE,pic
    check(report['sha256']==SHA and report['doors']==dict(cases=19,windows=54,presses=54)and
          report['routes']==dict(thomas=137415,pictures=68,clue=4,quest_pictures=46) and
          report['cpu']==dict(earlier=9225,new=15,rejected=54)and report['markers']==229379 and
          report['switches']==1904 and report['parent']==v.SHA,'Incomplete home proof')
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>RS3 · Thomas’s home in Pidona</title><style>{STYLE}h3{{margin-top:1.8em}}</style>
<main><small>ROMANCING SAGA 3 / PRIVATE SORREL STUDY / PIDONA</small>
<h1>At Thomas’s door</h1>
<aside>Katarina reaches the doorman from power-on. We kept the three Steam entries and all three button presses. The last answer depends on whether Thomas is home.</aside>
<nav><a href="#absence">When Thomas is away</a><a href="#names">Edited names</a>
<a href="../../sorrel/audit/index.html">Story audit</a><a href="results.json">Test results</a></nav>''']
    def pair(title,one,two):
        page.append('<h3>'+title+'</h3><section>')
        for case,frame,caption in (one,two):
            page.append(pic(root,root/case/f't{frame}.png',caption))
        page.append('</section>')
    def compare(title,key,frame):
        pair(title,('control/'+key,frame,'Before'),('trial/'+key,frame,'English trial'))
    compare('Ahem... And who might you be?','ordinary',28480)
    compare("Oh, you're a friend of Master Thomas, you say?",'ordinary',28590)
    compare('Master Thomas is in the room to the far left.','ordinary',28710)
    page.append('''<h2 id="absence">When Thomas is away</h2>
<p>For the alternate reply we set his absence flag just before the second press at frame 28600. Both versions send the party outside at the same time.</p>''')
    compare("I'm afraid Master Thomas is away at the moment.",'away',28710)
    pair('Where control returns',('trial/ordinary',28900,'Thomas is home'),('trial/away',28900,'Thomas is away'))
    page.append('''<h2 id="names">Master and the live name</h2>
<p>These checks use temporary names and the Thomas character ID at a checkpoint. His regular route skips the question. We compared each white letter against the Bold font, including the comma. On the absence page only the blinking arrow differs between the two Thomas recordings.</p>''')
    pair('Same spelling, same lettering',('trial/ordinary',28590,'Default Thomas'),('trial/ordinary-Thomas',28590,'Typed Thomas'))
    for label,one,two in [('One letter','I','W'),('Two letters','Li','WW'),('Four and eight letters','Luna','WWWWWWWW')]:
        pair(label,('trial/ordinary-'+one,28590,one),('trial/ordinary-'+two,28590,two))
    pair('The two answers',('trial/ordinary-Luna',28710,'Luna'),('trial/away-WWWWWWWW',28710,'Eight W’s'))
    page.append('''<h2>What the tests caught</h2>
<p>An earlier attempt changed a forest encounter on Thomas’s route. Another put one white pixel above “Master”. The corrected path keeps the native entrance check and switches to English only when the doorman speaks. All 137,415 Thomas samples and 68 pictures match.</p>
<p>We checked 54 English windows across 19 paired visits, including a silent entrance. The follow-up tests cover the jewel purchase, declining the purchase, missing the hint and an ordinary visit. All 46 later pictures, the recorded controller inputs and the quest flags agree. The Pidona text changes work RAM, and the game can finish drawing a reply a few frames earlier or later.</p>
</main></html>''')
    (root/'index.html').write_text(''.join(page))
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    from . import pidona_home_cpu,parsley_dialogue_check
    import sys
    if sys.argv[1:]==['--record']:
        base=v.read()
        trial=home.build(base)
        replay(ROOT,base,trial)
        pidona_home_cpu.record(ROOT/'cpu',base,trial)
        parsley_dialogue_check.probe(ROOT/'command',trial,inn_limit=0xcc40,home=True)
    result=verify()
    gallery(result)
    print(ROOT/'index.html')
