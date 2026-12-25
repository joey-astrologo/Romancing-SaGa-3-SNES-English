"""Check the Myules slot through the Japanese cartridge, previews and English menu trial."""
from concurrent.futures import ThreadPoolExecutor
import json
from PIL import Image, ImageChops
from . import hemlock_aliases as names, myules_saves as s, shop_prompts
from .remaster import check

r,ROOT=s.r,s.ROOT
NATURAL='ac5311c5f73ecb3e379065493ef18b7d2071b15ffd1bdd8102032ff63fe80533'
CORES={'snes9x':'Snes9x','bsnes':'bsnes','bsnes2014_accuracy':'bsnes2014'}
BOX={'party':(112,56,240,72),'status':(112,16,240,32)}
CROSS={'native':'third','third':'third','aliases':'third','aliases_old':'hemlock'}


def versions():
    v=s.versions()
    v['aliases']=names.apply(v['third'])
    check(r.sha(v['aliases'])==names.SHA,'Changed menu trial')
    return v


def record(root):
    """Capture into a fresh directory. Each job has its own ROM, home and battery."""
    v=versions()
    def run(jobs):
        with ThreadPoolExecutor(2)as pool:
            work=[pool.submit(s.capture,root/folder,v[version],lib,
                              None if seed is None else root/seed/'battery.bin',roll)
                  for folder,version,lib,seed,roll in jobs]
            for result in work:
                result.result()
    run([('first','third','snes9x',None,'cold'),('check/hemlock','hemlock','snes9x',None,'cold')]+
        [(f'roll{i}','third','snes9x',None,i)for i in range(8)]+
        [(f'{batch}/{version}/{lib}',version,lib,None,'cold')
         for batch in ('extended','repeat') for version in ('third','hemlock') for lib in r.LIBRETRO[:2]])
    run([(f'{label}/{lib}/{i}',version,lib,f'roll{i}',i)
         for label,version in (('reboot','third'),('aliases','aliases'))for lib in CORES for i in range(8)]+
        [(f'previous/{version}/{i}',version,'snes9x',f'roll{i}',i)
         for version in ('native','juniper','hemlock') for i in range(8)]+
        [(f'cross/{writer}/{label}/{lib}',label.split('_')[0],lib,f'extended/{source}/{writer}','cold')
         for label,source in CROSS.items() for writer in r.LIBRETRO[:2] for lib in CORES])


def validate_roll(n,data,reference):
    check(r.sha(reference)==NATURAL and n in range(8),'Unexpected reference or roll')
    check(len(data)==8192 and data[45:47]==bytes([33+n,18]),'Wrong saved actor')
    check(data[2:4]==bytes([(0xd4,0xd5,0xd5,0xd5,0xd6,0xd6,0xd6,0xd6)[n],0x49+n]) and
          data[:2]+data[4:45]+data[46:]==reference[:2]+reference[4:45]+reference[46:],
          'Unexpected save difference')


def inspect(folder,sha,lib,roll,seed=None):
    load=seed is not None
    battery=(folder/'battery.bin').read_bytes()
    check(len(battery)==8192 and 33<=battery[45]<=40 and battery[46]==18 and
          (battery==seed if load else battery!=s.savegame.BLANK),'Invalid or changed battery')
    meta=json.loads((folder/'run.json').read_text())
    check((folder/'sha256.txt').read_text().strip()==sha and meta==dict(
        roll=str(roll),seed=r.sha(seed if load else s.savegame.BLANK),sram=r.sha(battery),core=lib),
          'Wrong cartridge, roll or save source')
    report=json.loads((folder/'core.json').read_text())
    shots=s.LOAD if load else s.SAVE
    if not load and lib!='snes9x':
        shots={k+1500:v for k,v in s.SAVE.items()}
        shots.update({19776:'approach',19997:'catch',21890:'alias'})
    check(report['captures']=={str(k):v for k,v in shots.items()} and report['frames']==max(shots)
          and report['core']==CORES[lib] and report['route']==('load'if load else 'save')
          and {f.stem for f in folder.glob('*.png')}==set(shots.values()),'Incomplete replay')
    frames=(681,941,1130) if load else (21950,22151,22273,22400)
    check({p.name for p in folder.glob('w*.bin')}==
          (set() if lib=='bsnes' else {f'w{i}.bin' for i in frames}),'Missing party observation')
    if lib!='bsnes':
        for i in frames:
            ram=(folder/f'w{i}.bin').read_bytes()
            check(len(ram)==131072 and ram[0xf000]==7 and ram[0xf319]==2 and
                  ram[0xf080:0xf082]==battery[45:47],'Wrong live party')
    return battery


def picture(folder,screen):
    with Image.open(folder/(screen+'.png'))as im:
        check(im.size==(512,224) and im.mode=='RGB','Changed menu format')
        return im.copy()


def validate_name(im,screen,i,lib):
    area=im.crop(BOX[screen])
    expected={(x-1,y-1)for x,y in shop_prompts.latin.compose(names.NAMES[i],shop_prompts.batch.FONT)[0]}
    if lib=='bsnes':
        # The core blends adjacent columns on the high-resolution surface.
        expected|={(x+1,y)for x,y in expected}
    ink={(x,y)for y in range(16)for x in range(128)if area.getpixel((x,y))[0]<100}
    check(ink==expected,'Incorrect alias pixels '+names.NAMES[i]+' '+screen)


def compare(left,right,i,lib,*,english=True):
    for screen in ('load','restored'):
        check((left/(screen+'.png')).read_bytes()==(right/(screen+'.png')).read_bytes(),
              'Changed reload '+screen)
    for screen,box in BOX.items():
        a,b=picture(left,screen),picture(right,screen)
        if english:
            validate_name(b,screen,i,lib)
        diff=ImageChops.difference(a,b).getbbox()
        x,y,x2,y2=box
        check(diff and diff[0]>=x and diff[1]>=y and diff[2]<=x2 and diff[3]<=y2,
              'Missing change or pixels outside '+screen+' name')


def verify(root=ROOT):
    sha={k:r.sha(v) for k,v in versions().items()}
    cold=inspect(root/'first',sha['third'],'snes9x','cold')
    check(cold==inspect(root/'check/hemlock',sha['hemlock'],'snes9x','cold')
          and r.sha(cold)==NATURAL,'Unexpected controller save')
    for n in range(8):
        writer=root/f'roll{n}'
        seed=inspect(writer,sha['third'],'snes9x',n)
        validate_roll(n,seed,cold)
        check((writer/'w21950.bin').read_bytes()==(s.cart.ROOT/f'roll{n}/w21950.bin').read_bytes(),
              'Party differs from recruitment')
        for lib in CORES:
            a,b=(root/label/lib/str(n) for label in ('reboot','aliases'))
            inspect(a,sha['third'],lib,n,seed)
            inspect(b,sha['aliases'],lib,n,seed)
            compare(a,b,n,lib)
            if n:
                compare(a.parent/'0',a,n,lib,english=False)
        original=root/'reboot/snes9x'/str(n)
        for version in ('native','juniper','hemlock'):
            d=root/'previous'/version/str(n)
            inspect(d,sha[version],'snes9x',n,seed)
            for screen,box in BOX.items():
                check(picture(original,screen).crop(box).tobytes()==picture(d,screen).crop(box).tobytes(),
                      'Legacy name mismatch')
            if version=='hemlock':
                for name in s.LOAD.values():
                    check((d/(name+'.png')).read_bytes()==(original/(name+'.png')).read_bytes(),
                          'Changed Hemlock reload')
    return extended(root,sha)


def extended_slot(data,cold):
    """Longer replay. Limit variation to checksum, draw, time and four map actors."""
    allowed={2,3,45,0x106,0x7ab,0x7ad,0x7b7}
    for start in range(0x7c0,0x800,24):
        allowed.update(start+i for i in (1,2,3,4,5,13,14,15))
    check(len(data)==8192 and r.sha(cold)==NATURAL and 33<=data[45]<=40
          and data[0x106]==49 and data[0x7b7] in (1,129)
          and all(x==y or i in allowed for i,(x,y)in enumerate(zip(data,cold))),
          'Unexpected long-route save difference')


def extended(root,sha):
    cold=(root/'first/battery.bin').read_bytes()
    results={}
    for writer in r.LIBRETRO[:2]:
        results[writer]={}
        files={}
        for source in ('hemlock','third'):
            runs=[]
            for batch in ('extended','repeat'):
                folder=root/batch/source/writer
                seed=inspect(folder,sha[source],writer,'cold')
                extended_slot(seed,cold)
                runs.append(dict(alias=names.NAMES[seed[45]-33],battery=r.sha(seed),y=seed[0x7ad]*8))
                if batch=='extended':
                    files[source]=seed
            results[writer][source]=runs
        for label,source in CROSS.items():
            seed=files[source]
            for reader in CORES:
                folder=root/'cross'/writer/label/reader
                inspect(folder,sha[label.split('_')[0]],reader,'cold',seed)
                i=seed[45]-33
                if label=='aliases':
                    compare(folder.parent.parent/'third'/reader,folder,i,reader)
                elif label=='aliases_old':
                    for screen in BOX:
                        validate_name(picture(folder,screen),screen,i,reader)
                else:
                    for screen,box in BOX.items():
                        original=root/'reboot'/reader/str(i)
                        check(picture(folder,screen).crop(box).tobytes()==
                              picture(original,screen).crop(box).tobytes(),'Changed imported name')
                if reader!='bsnes':
                    ram=(folder/'w681.bin').read_bytes()
                    check(int.from_bytes(ram[0xd9aa:0xd9ac],'little')==seed[0x7ac]*8
                          and int.from_bytes(ram[0xd9ac:0xd9ae],'little')==seed[0x7ad]*8,
                          'Wrong restored coordinates')
    return dict(sha256=sha,writers=18,reloads=96,english=36,natural=results)


def gallery(root=ROOT):
    from os.path import relpath
    from html import escape
    from . import redwood
    results=verify(root)
    results['redwood']=redwood.batteries()
    out=redwood.ROOT/'batteries'
    def photo(folder,screen,label):
        url=escape(relpath(folder/(screen+'.png'),root),quote=True)
        return f'<figure><figcaption>{escape(label)}</figcaption><a href="{url}"><img loading="lazy" src="{url}" alt="{escape(label)}"></a></figure>'
    body=['''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Myules · Saving Tatyana’s name</title>
<style>body{background:#122628;color:#f6ecd5;margin:auto;max-width:1100px;font:17px/1.52 system-ui;padding:3%}
main{margin-bottom:5em}small,figcaption,a{color:#8de0cb}h1{font:normal clamp(2.4em,5vw,4em) Georgia;margin:.3em auto}
h2{font:normal 2em Georgia;border-top:1px solid #477672;padding-top:.7em}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:1em}
figure{margin:0}img{width:100%;image-rendering:pixelated}p{max-width:76ch}summary{padding:.7em 0;cursor:pointer}
nav{display:flex;gap:1em;flex-wrap:wrap}strong{color:#ffdb96}</style>
<main><small>REDWOOD &nbsp; / &nbsp; PRIVATE EMULATOR STUDY</small><h1>What survives a restart?</h1>
<p>The game saves Tatyana’s alias as a number. Each pair loads the same 8 KiB save into two freshly started emulator processes. The English name comes from the cartridge. The save itself stays unchanged.</p>
<p><strong>18 writes and 96 reloads</strong> on the recruitment and menu studies, including reads on the Japanese cartridge, Juniper Events and Hemlock. Redwood adds three natural writes, three fresh starts and 24 imports across three cores.</p>
<nav><a href="#roll4">Souffle</a><a href="#roll1">Mille Feuille</a><a href="#repeat">Other cores</a>
<a href="../hemlock-aliases/index.html">More menu screens</a><a href="results.json">Verification</a></nav>
<p>Souffle came up naturally on Snes9x. To cover all eight names, a test selected the random input once per run. The SFC code created the party member and wrote the save. All eight selections changed only the name ID and two check bytes between saves.</p>''']
    for i in (4,1,0,2,3,5,6,7):
        n=names.NAMES[i]
        left,right=root/'previous/hemlock'/str(i),out/'snes9x'/str(i)
        body.append(f'<h2 id="roll{i}">{n} <small>· ID {i+33}</small></h2>')
        for screen,label in (('party','Party'),('status','Equipment')):
            if screen=='status':
                body.append('<details><summary>Show Equipment</summary>')
            body.append('<section>'+photo(left,screen,'Hemlock · '+label)+photo(right,screen,'Redwood · '+label)+'</section>')
        body.append('</details>')
    body.append('''<h2 id="repeat">Different rolls, same save format</h2>
<p>The roaming girl sometimes catches Katarina later on the bsnes cores. The replay continues pressing A every 150 frames for ten more presses before opening the menu. On bsnes Accuracy, repeating identical inputs on the same recruitment cartridge yielded Tarte and Bavarois. The first two pictures show the different encounters before the translated third exchange.</p><section>''')
    for batch in ('extended','repeat'):
        body.append(photo(root/batch/'third/bsnes2014_accuracy','approach',
                          'Frame 19,776 · '+('first run' if batch=='extended' else 'repeat')))
    body.append('''</section><p>On bsnes 115 both builds drew Candy. The saves differed in two check bytes and the map actor records. These tests check that each saved name returns on load. They do not require identical later movement.</p>''')
    for lib,row in results['redwood']['cores'].items():
        body.append('<h3>'+CORES[lib]+' · '+row['name']+'</h3><section>'+
                    photo(out/lib/'new','party','Redwood · before saving')+
                    photo(out/lib/'restart','party','Redwood · after restart')+'</section>')
    (root/'results.json').write_text(json.dumps(results,indent=2)+'\n')
    (root/'index.html').write_text(''.join(body)+'</main></html>')
    return results
