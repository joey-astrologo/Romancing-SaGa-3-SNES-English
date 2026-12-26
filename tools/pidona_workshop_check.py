"""Private workshop controller proofs, pixel comparison and local evidence."""
from . import pidona_workshop_run as u, kalmia_check as kc, latin
from .fennel_preview import STYLE,pic
from .remaster import check

w,r,ROOT=u.w,u.r,u.ROOT
CASES=('cold',*u.PIRATES,'decline','slow',*u.VOICES)
STORY=(29628,29788,29948,30108,30268,30345,30428,30588)
FRAMES={
    28348:(63884,0,16,79),28411:(63893,0,16,63),28508:(63902,0,96,71),
    28828:(63915,0,40,135),28988:(63934,0,16,23),29148:(63939,0,40,135),
    29308:(63939,1,40,135),29468:(63992,0,16,23),
    **{t:(64003,i,16,15)for i,t in enumerate(STORY)},30748:(64069,0,16,15),
    30908:(64080,0,16,135),30985:(64080,1,16,135),31068:(64099,0,16,23),
    31228:(64120,0,24,39),31388:(64139,0,24,39),31548:(64154,0,48,143),
    31708:(64157,0,24,39),31868:(64161,0,48,143),32028:(64161,1,48,143),
    32188:(64183,0,24,39),32348:(64183,1,24,39),32508:(64202,0,48,143),
    32668:(64202,1,48,143)}
OTHER={28988:28828,29148:28988,29308:28988,29468:29308,31548:31388,31708:31548,
       31868:31708,32028:31708,32188:32028,32348:32028,32508:32348,32668:32348}
SHIP={32110:(0,0,48,143),32188:(0,1,48,143),32348:(1,0,48,143),
      32668:(2,0,16,15),32828:(3,0,40,135),32988:(4,0,16,15)}
SAILORS={'herman':(64233,64244,64253,64259,64267),'black':(64293,64304,64313,64321,64329)}


def letter(data,source,role):
    n,i,x,y=source
    page=(data['voices'][n,role]if n in w.ROLES else data['pages'][n])[i]
    def layout(line):
        return ' '*round((224-w.f.batch.width(line))/8)+line if n==64003 else line
    return {(x+a,y+16*j+b)for j,row in enumerate(page)for a,b in latin.compose(layout(row),w.f.batch.FONT)[0]}


def ink(folder,key,tick,info):
    from PIL import Image
    role=u.VOICES.get(key,6)
    def ship(t):
        idx,i,x,y=SHIP[t]
        return letter(info,(SAILORS[key][idx],i,x,y),6)
    frames=FRAMES
    if key in u.PIRATES:
        white=ship(tick)
        if tick<32668:
            white.update(letter(info,frames[31708],6))
        if tick>32668:
            white.update(ship(32668 if tick==32828 else 32828))
    else:
        if key=='slow':
            at={30588:30345,30645:30345,31285:30985,31528:31228,32968:32668}[tick]
        else:
            at=tick
        white=letter(info,frames[at],role)
        if at in OTHER:
            white.update(letter(info,frames[OTHER[at]],role))
    red=set()
    if key not in u.PIRATES and at==31228:
        red=letter(info,(64124,0,24,55),role)
        if key!='decline':
            white,red=red,white
    path=folder/f't{tick}.png'
    with Image.open(path)as frame:
        check(frame.size==(256,224)and frame.format=='PNG','Unexpected frame')
        pixels=list(frame.convert('RGB').getdata())
    for color,want in [((255,255,255),white),((255,182,180)if key=="decline"else(255,157,156),red)]:
        actual={(i%256,i//256)for i,v in enumerate(pixels)if v==color}
        check(want==actual,'Unexpected workshop ink '+str(path)+' '+str(sorted(want^actual)[:3]))


def visible(key):
    if key in u.PIRATES:
        return tuple(SHIP)
    if key in u.VOICES:
        return u.VOICED
    if key=='slow':
        return (30588,30645,31285,31528,32968)
    return (31228,)if key=='decline'else tuple(FRAMES)


def read(folder,digest,key,english=True):
    lo,tape,shots=u.inputs(key,english)
    rows=kc.read(folder,digest,tape,shots,lo)
    end=33028 if key in u.PIRATES else 31404 if key=='decline'else 33006 if key=='slow'else 32706
    check(rows[end-1-lo][7]=='1'and rows[end-lo][7]=='0'and
          rows[-1][1:5]==['50A'if key=='decline'else'B3C','307','112','136'] and
          rows[-1][9]=='560'and rows[-1][11]=='2100','Wrong handoff '+key)
    if key=='cold':
        check(rows[27829][1:5]==['505','306','192','168']and rows[27847][2]=='307'and
              rows[31388][1]==('506'if english else'BB6'),'Wrong basement entry')
    if key in u.PIRATES:
        check(rows[32188-lo][1]==('507'if key=='herman'else'508'),'Wrong Jackal testimony')
    ram=(folder/f'w{len(tape)-1}.bin').read_bytes()
    check(ram[0xf4be]==u.VOICES.get(key,6),'Changed speaker')
    if key=='decline':
        check(ram[0xf100]==0 and ram[0xf319]==2 and ram[0xf48e]==0x13,'Unexpected recruitment')
    else:
        check(ram[0xf100]==0x19 and ram[0xf319]==3 and ram[0xf48e]==0x1a,'Nora did not join')
    return rows


def gameplay(before,after):
    check(len(before)==len(after),'Changed duration')
    for a,b in zip(before,after):
        check(a[0]==b[0]and a[2:5]==b[2:5]and a[7]==b[7]and a[9:13]==b[9:13],
              'Changed map, position, movement, control, RNG, clock, funds or party at '+a[0])


def path(root,key,label='trial'):
    return (root if key=='cold'else root/key)/label


def joined(root,image,reference=ROOT):
    info=w.event(w.parent())
    count=0
    for key in CASES:
        folder=path(root,key)
        stand=path(reference,key)
        rows=read(folder,r.sha(image),key)
        old=read(stand,u.SHA,key)
        check(all(a[:13]==b[:13]for a,b in zip(rows,old)),'Joined trace changed '+key)
        for shot in stand.glob('t*.png'):
            check(shot.read_bytes()==(folder/shot.name).read_bytes(),'Joined image changed '+str(shot))
        for tick in visible(key):
            ink(folder,key,tick,info)
            count+=1
    return len(CASES),count


def verify_names(folder,base,trial):
    def cpu(part,image):
        check((folder/part/'sha256.txt').read_text()==r.sha(image),'Wrong name test image')
        rows=[line.split()for line in (folder/part/'name.tsv').read_text().splitlines()]
        check(len(rows)==30,'Incomplete name probes')
        for i,row in enumerate(rows):
            hit=9<=i<12 or (part=='trial'and i<9)
            visit=part=='trial'and not (9<=i<12 or 24<=i<27)
            check(row[:4]==[str(i),str(int(visit)),str(int(hit)),'8191'],'Wrong name dispatch')
            if hit:
                src=0x55d208+64*i if i<9 else 0x556300+64*(i-9)
                check(bytes.fromhex(row[-1])==image[src:src+64],'Incorrect name mask')
        return rows
    before,after=cpu('base',base),cpu('trial',trial)
    check(all(a[2:]==b[2:]for a,b in zip(before[9:],after[9:])),'Changed B59 hit or miss state')
    return len(after)


def verify(root=ROOT):
    base=w.parent()
    trial=w.build(base)
    check(r.sha(base)==w.PARENT and r.sha(trial)==u.SHA,'Changed workshop images')
    info=w.event(base)
    screens=frames=0
    visited=set()
    for key in CASES:
        before=read(path(root,key,'base'),w.PARENT,key,False)
        after=read(path(root,key),u.SHA,key)
        gameplay(before,after)
        cursors={int(row[5],16)for row in after}
        visited.update(cursors)
        if key in u.VOICES or key=='cold':
            for (line,speaker),path_marks in info['paths'].items():
                own=info['paths'][line,u.VOICES.get(key,6)]
                want=set(own)if path_marks==own else set()
                check(cursors.intersection(path_marks)==want,'Wrong protagonist branch')
        if key in ('cold','slow'):
            for tick in u.EXTRA:
                tap=tick+300*(key=='slow')
                rows={int(row[0]):row for row in after}
                check(rows[tap][14]=='8'and rows[tap][5]==rows[tap-12][5]==rows[tap+1][5]
                      and rows[tap+2][5]!=rows[tap][5],'Extra page did not wait for input')

        if key=='cold':
            check(before[:27829]==after[:27829],'Changed prior campaign')
        for tick in visible(key):
            ink(path(root,key),key,tick,info)
            screens+=1
        frames+=len(before)+len(after)
    check(visited.issuperset(info['marks'])and all(at in visited for n,at in info['pauses']),'Missing block or pause')
    probes=u.probes
    old=probes.azalea_routes.evidence(u.t.ROOT/'route/trial',w.PARENT)
    actual=probes.azalea_routes.evidence(root/'route',u.SHA)
    check(probes.expected(old,info)==actual,'Unexpected marker or selector route')
    return dict(screens=screens,frames=frames,pairs=len(CASES),marks=len(info['marks']),
                masks=verify_names(root/'names',base,trial),records=len(w.SOURCES))


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pidona workshop · Nora and Cain</title><style>{STYLE}</style>
<main><small>ROMANCING SAGA 3 / PIDONA • Snes9x</small><h1>Nora and Cain</h1>
<p>From a cold start, Katarina and Tatyana reach Pidona by ferry and descend into the smithy. Compare the original Japanese with 29 Steam records across events 505–508. The same walk reaches the stairs on frame 27829 and recruits Nora by frame 32706.</p>
<nav><a href="#legend">The spear</a><a href="#choice">The choice</a><a href="#voices">Voices</a><a href="#pirates">Jackal</a></nav>''']
    def pair(key,tick,other,title):
        out.append('<section>'+pic(root,path(root,key,'base')/f't{other}.png',f'Kalmia · frame {other}')+
                   pic(root,path(root,key)/f't{tick}.png',f'{title} · frame {tick}')+'</section>')
    pair('cold',27145,27145,'Western door')
    for tick,(n,i,x,y)in FRAMES.items():
        if tick==29628:
            out.append('<h2 id="legend">The Matriarch’s Spear</h2><p>English uses eight centered pages. The original script uses seven. The Japanese and English page boundaries follow different sentences. The comparison shows the nearest corresponding passage.</p>')
        if tick==30748:
            out.append('<h2>Cain’s account and Nora’s answer</h2><p>The answer retains Steam’s second pause. An extra press at 31000 restores the same transition to the choice.</p>')
        if tick==31228:
            out.append('<h2 id="choice">Help Nora</h2><p>The game reads Nora’s name from slot 19 for the shout, the highlighted choice and the introduction. The last two have five blank pixels before the name. Steam omits her direct address in the previous speech.</p>')
        other={30108:29948,30268:30108,30345:30268,30985:30908}.get(tick,tick)
        pair('cold',tick,other,'Steam '+('64120 and 64124'if n==64120 else str(n)))
    pair('cold',32760,32760,'Nora joins')
    out.append('<h2>Stand back and watch</h2><p>Controller replay from the same choice. Nora leaves. Her next line in 50A remains Japanese in this study.</p>')
    pair('decline',31228,31228,'Second choice')
    pair('decline',31400,31400,'Exit')
    out.append('<h2 id="voices">Other protagonists</h2><p>Assisted replays vary only the dialogue role. Katarina remains on the map. Expand a speaker to compare the workshop, spear and travel responses.</p>')
    for key,role in u.VOICES.items():
        out.append('<details><summary>'+kc.PEOPLE[role]+'</summary>')
        for tick in u.VOICED:
            pair(key,tick,tick,'Steam '+str(FRAMES[tick][0]))
        out.append('</details>')
    out.append('<h2 id="pirates">Jackal’s fate</h2><p>Assisted probes change one party flag at the lead about the coral earring. They exercise the alternate lines without recruiting a pirate. The placeholder on the map is not evidence of that character’s sprite or recruitment.</p>')
    for key in u.PIRATES:
        out.append('<h3>'+key.title()+'</h3>')
        for tick,(index,*_)in SHIP.items():
            pair(key,tick,32188 if tick==32110 else tick,'Steam '+str(SAILORS[key][index]))
    return '\n'.join(out+['</main></html>'])


if __name__=='__main__':
    print(verify())
    (ROOT/'index.html').write_text(gallery())
