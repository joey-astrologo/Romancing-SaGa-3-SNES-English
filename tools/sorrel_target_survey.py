"""Find remaining Japanese names on controller-selected battle targets."""
from . import rosemary_battle_probe as prior, oregano_battle as o
from .remaster import check

q,r,z=prior.q,prior.r,o.m.q.n.z
ROOT=r.WORK/'sorrel-targets'
BASE=r.WORK/'sorrel/guarded/AB/campaign/test.sfc'
SHA='58a8201641b11f562b566b1f313e358411c665eb0195476aa184d5bf4dceff5a'
STEPS=prior.STEPS


def capture(hero):
    image=BASE.read_bytes()
    check(r.sha(image)==SHA,'Wrong Sorrel source')
    q.n.th.loanne_gate.h._capture(ROOT/hero,image,SHA,hero,module='tools.sorrel_target_survey')


if __name__=='__main__':
    import sys
    from unittest.mock import patch
    with patch.object(q,'FRAMES',STEPS):
        q.worker(*sys.argv[1:])


TARGETS={
    'Caldawing':('enemies',223,0x3d1178,'ガルダウイング',(30,7,136,23),{'thomas':12675,'khalid':10150}),
    'Archanoid':('enemies',192,0x3d1080,'アルカノイド',(30,7,120,23),{'thomas':44050,'khalid':53750}),
    'Helldiver':('enemies',208,0x3d1100,'ヘルダイバー',(30,7,120,23),{'thomas':81525}),
    'Fleuret':('items',48,0x3d0400,'フルーレ',(30,31,96,47),{'thomas':39325}),
    'Evil Ogre':('enemies',31,0x3d0b78,'悪鬼',(30,7,64,23),{'khalid':65425}),
}
HITS={'Caldawing':(45,42),'Archanoid':(27,21),'Helldiver':(20,0),'Fleuret':(20,0),'Evil Ogre':(0,19)}
FRAMES={'thomas':'ac88c27ac12ed2394747e40eca79c8aa32b83cbb2a051973c6277e0f6d728a3f',
        'khalid':'5c6626129461892219c18f407a4ca28f3b02e56a1dbdb89f0984e407793d7994'}
BOSS='239bfd810ae06934bf773f24ec2207cb66d7f288f9bc4c76e20a3d47c0219c8c'
LAST=(71200,71250,71275)
LINE=('{LAST_ATTACKER_PC}\n・・・恐るべし・・・','{LAST_ATTACKER_PC}\nis way too strong...')


def sources():
    from contextlib import closing
    import sqlite3
    from . import batch, target_grove, target_cedar, name_entry
    image=BASE.read_bytes()
    check(r.sha(image)==SHA and image[0x244db:0x244df]==bytes.fromhex('22804dea'),'Changed target entry')
    for loc,name in ((target_grove.CODE,'target_grove'),(target_cedar.CODE,'target_cedar')):
        data=name_entry.assemble(name)
        check(image[loc:loc+len(data)]==data,'Changed target reader '+name)
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for name,(group,key,offset,ja,_,_)in {**TARGETS,'Mikhail':('characters',5,0x3d14a8,'ミカエル',None,None)}.items():
            row=db.execute('SELECT offset,raw,decoded,archive_ja,archive_en FROM slots WHERE category=? AND slot=?',
                           (group,key)).fetchone()
            check(row==(offset,image[offset:offset+8],ja,ja,name),'Unconfirmed slot '+name)
        check(db.execute("select ja,en from strings where category='final_battle' and id=1").fetchone()==LINE and
              image[0x3d9864:0x3d9866]==bytes.fromhex('3c01') and
              image[0x3d9b3c:0x3d9b4b]==bytes.fromhex('27253c24ececec221c78dd5cececec'),
              'Different last attacker phrase')
    return {text:batch.width(text)for text in (*TARGETS,'Mikhail',LINE[1].splitlines()[1])}


def _crop(raw,box):
    x,y,x1,y1=box
    return b''.join(raw[j*512+x*2:j*512+x1*2]for j in range(y,y1))


def _frames(hero):
    d=ROOT/hero
    check((d/'sha256.txt').read_text().strip()==SHA and r.sha((d/'frames.tsv').read_bytes())==FRAMES[hero],
          'Unrelated survey replay')
    ledger=(d/'frames.tsv').read_text().splitlines()
    pixels=z.stream(d/'screens.z',114688,STEPS[hero])
    ram=z.stream(d/'memory.z',131072,STEPS[hero])
    for n,t in enumerate(STEPS[hero]):
        (u,raw),(v,memory)=next(pixels),next(ram)
        check(t==u==v and ledger[n].split()==[str(t),'256','224',r.sha(raw)],'Detached survey picture')
        yield t,raw,memory
    check(next(pixels,None)is next(ram,None)is None and len(ledger)==len(STEPS[hero]),'Extra survey evidence')


def survey(write=False):
    from tempfile import TemporaryDirectory
    from pathlib import Path
    import json
    widths=sources()
    refs={}
    ledger=(ROOT/'khalid'/'boss.tsv').read_bytes()
    check(r.sha(ledger)==BOSS and ledger==(BASE.parent/'palace/trial/boss.tsv').read_bytes(),
          'Palace captures disagree')
    boss={int(row[0]):row[3]for line in ledger.decode().splitlines()if(row:=line.split())}
    for hero in STEPS:
        for t,raw,mem in _frames(hero):
            if hero=='khalid'and t in LAST:
                check(r.sha(raw)==boss[t] and mem[0x965]==0x32 and mem[0x99e:0x9a0]==b'\x4c\x15'
                      and mem[0x9ac]==0xfd,'Unrelated boss dialogue')
            elif not any(v[5].get(hero)==t for v in TARGETS.values()):
                continue
            refs[hero,t]=raw
    patterns={}
    for key,(_,_,_,_,box,examples)in TARGETS.items():
        actor=next(iter(examples))
        sample=_crop(refs[actor,examples[actor]],box)
        # Ignore the moving field behind the translucent panel. Match the
        # exact white ink plus each sampled dark outline pixel.
        patterns[key]=([(i,sample[i:i+2])for i in range(0,len(sample),2)
                        if sample[i:i+2]in (b'\xfb\xde',b'\xc3\x18')],sum(sample[i:i+2]==b'\xfb\xde' for i in range(0,len(sample),2)))
    hits={name:{k:[]for k in STEPS}for name in TARGETS}
    for hero in STEPS:
        for t,raw,mem in _frames(hero):
            for name,(group,slot,pc,ja,box,examples)in TARGETS.items():
                patch=_crop(raw,box)
                pixels,total=patterns[name]
                if not all(patch[i:i+2]==v for i,v in pixels)or sum(patch[i:i+2]==b'\xfb\xde' for i in range(0,len(patch),2))!=total:
                    continue
                ptr=int.from_bytes(mem[0x9aa:0x9ad],'little')
                if group=='enemies':
                    check(ptr==pc+0xc00000 and mem[0x97e:0x980]==b'\x05\x01','Unexpected target origin')
                else:
                    check(ptr in (0xfd14b0,0xd7e106),'Unexpected command origin')
                hits[name][hero].append(t)
    check({name:tuple(len(v[k])for k in ('thomas','khalid'))for name,v in hits.items()}==HITS,
          'Different Japanese label coverage')
    for (hero,t),raw in refs.items():
        with TemporaryDirectory()as tmp:
            dst=Path(tmp)/f'{hero}-{t}.png'
            z.gate.a.CORE.png(dst,raw,256,224,512,2)
            if write:
                (ROOT/dst.name).write_bytes(dst.read_bytes())
            check((ROOT/dst.name).read_bytes()==dst.read_bytes(),'Stale name evidence')
    report=dict(sha=SHA,samples={k:len(v)for k,v in STEPS.items()},widths=widths,hits=hits)
    for file,data in (('index.html',gallery(report)),('survey.json',json.dumps(report,indent=2)+'\n')):
        if write:
            (ROOT/file).write_text(data)
        check((ROOT/file).read_text()==data,'Stale target survey')
    return report


def gallery(report):
    from . import coriander_growth as g
    html=[g.STYLE.replace('Thomas · Party growth','Thomas and Khalid · Target survey'),'''<h1>Remaining Japanese battle labels</h1>
<p>The highest priority is the red enemy selection panel. Three names account for 155 sampled pictures across
both routes. Their attacking-name panels already have English graphics in earlier work.</p>
<p>These are controller replays of Sorrel. Samples occur every 25 frames in selected combat windows.
Counts measure sampled pictures. Several pictures can show the same turn. All images show the actual game.
English names below each heading come from the local Steam files.</p>''']
    for name,(kind,key,pc,ja,box,examples)in TARGETS.items():
        counts=HITS[name]
        html.append(f'<h2>{ja} · {name}</h2><p>{kind.capitalize()} {key} · FD:{pc&0xffff:04X} · '
                    f'Bold width {report["widths"][name]} pixels · Thomas {counts[0]} and Khalid {counts[1]} samples.</p>')
        if name=='Evil Ogre':
            html.append('<p>The name requires a wider frame than the original two characters. This is a separate placement decision.</p>')
        if name=='Fleuret':
            html.append('<p>This is Monika’s blue weapon command, handled separately from enemy targeting.</p>')
        html.append('<section>')
        for hero,t in examples.items():
            html.append(g._figure(ROOT/f'{hero}-{t}.png',f'{hero.title()} · {t:,}'))
        html.append('</section>')
    html.append('''<h2>Palace defeat line</h2><p>Steam final_battle 1 identifies the last attacker dynamically.
Here the first line is Mikhail and the second line reads “is way too strong...”. The original reveals
them in stages. The actor must be resolved at runtime. These pictures also match the full palace recording.</p><section>''')
    for t in LAST:
        html.append(g._figure(ROOT/f'khalid-{t}.png',f'Khalid · {t:,}'))
    html.append(f'</section><p>Private Sorrel cartridge <code>{SHA}</code></p></html>')
    return '\n'.join(html)
