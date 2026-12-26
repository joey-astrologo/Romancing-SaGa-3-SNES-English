"""Sequential Old Town and Dream Eater checks on Sundew."""
import json
from . import sundew as s, pidona_story_check as house, pidona_dream_check as dream
from .remaster import check

r,FINAL=s.r,s.FINAL


def images(root=FINAL):
    result=[(root/name).read_bytes()for name in ('without.sfc','control.sfc','test.sfc')]
    check(tuple(map(r.sha,result))==(s.WITHOUT,s.CONTROL,s.SHA),'Different Sundew cartridge')
    return result


def record(root=FINAL):
    without,control,image=images(root)
    for tag,study,base in [('story',house,without),('dream',dream,control)]:
        for english,cart in [(False,base),(True,image)]:
            for key in study.u.ALL:
                print(tag,'trial'if english else'base',key,flush=True)
                study.u.record(root/tag,cart,english,key)
    return write(root)


CONTROL_ENTER='bd00c32c8c593a4cfa31ac1fc7bd464e9a8c1ee0514a65fea782cb7df06e3f2a'
START=144216-house.u.DOOR


def entry(root):
    """The new 570 appears even on the cartridge without the earlier bedroom replies."""
    folder=root/'story/enter'
    original=house.ROOT/'enter'
    script=dream.ROOT/'dream/trial'
    lines=(script/'field.tsv').read_bytes().splitlines()[:145500-house.u.DOOR]
    check(len(lines)==5928 and lines[START].split()[1]==b'570','Missing dream reference')
    for side in ('base','trial'):
        current=folder/side
        prev=(original/side/'field.tsv').read_bytes().splitlines()
        raw=(current/'field.tsv').read_bytes()
        rows=raw.splitlines()
        check(len(rows)==len(lines)==len(prev)and rows[:START]==prev[:START],'Changed early bedroom')
        if side=='trial':
            check(rows==lines,'Translated entry differs from independent Dream recording')
        else:
            # The earlier Japanese party dialogue leaves different WRAM.
            # Pin the entire trace, including these hashes, and compare the
            # fourteen other columns to the independently recorded 570.
            check(r.sha(raw)==CONTROL_ENTER,'Changed Japanese bedroom control')
            for x,y in zip(rows[START:],lines[START:]):
                a,b=x.split(),y.split()
                check(a[:13]+a[14:]==b[:13]+b[14:],'Changed 570 handoff')
        for shot in current.glob('t*.png'):
            prior=script if shot.name=='t145500.png'else original/side
            check(shot.read_bytes()==(prior/shot.name).read_bytes(),'Different arrival picture '+str(shot))
    delta=[]
    for tick in (144470,145499):
        def changes(path):
            a,b=[(path/d/f'w{tick}.bin').read_bytes()for d in ('base','trial')]
            check(len(a)==len(b)==131072,'Wrong WRAM sample')
            return [(i,x,y)for i,(x,y)in enumerate(zip(a,b))if x!=y]
        old,now=changes(original),changes(folder)
        # One old direct-page difference disappears at the transition.
        # During Charl's wait, the four new differences are only stack bytes.
        if tick==144470:
            old.remove((0x9a,2,3))
            check(all((folder/d/f'w{tick}.bin').read_bytes()[0x9a]==2 for d in ('base','trial')),
                  'Different transition byte')
        else:
            old=sorted(old+[(0x1f70+i,a,b)for i,(a,b)in enumerate(zip(
                bytes.fromhex('246e06c0'),bytes.fromhex('2f9d65db')))])
        check(old==now,'Unexpected WRAM carry-over at '+str(tick))
        delta.append(len(now))
    check(delta==[256,27],'Changed previous bedroom effects')
    return dict(start=144216,ticks=len(lines)-START,carry=delta)


def story(root=FINAL):
    without,_,image=images(root)
    proof=house.verify(root/'story',control=without,image=image,end_pc='4DDA61')
    for key in house.u.ALL:
        if key=='enter':
            continue
        for side in ('base','trial'):
            prior=house.ROOT/key/side
            current=root/'story'/key/side
            check((current/'field.tsv').read_bytes()==(prior/'field.tsv').read_bytes(),'Different trace '+key)
            for shot in current.glob('t*.png'):
                check(shot.read_bytes()==(prior/shot.name).read_bytes(),'Different picture '+str(shot))
    return proof


def scenes(root=FINAL):
    _,control,image=images(root)
    return dream.verify(root/'dream',control=control,image=image,reference=dream.ROOT)


def verify(root=FINAL):
    return dict(story=story(root),dream=scenes(root),arrival=entry(root))


def write(root=FINAL):
    result=verify(root)
    for tag,page in [('story',house.gallery(root/'story',dream=True)),('dream',dream.gallery(root/'dream'))]:
        path=root/tag
        (path/'index.html').write_text(page)
        (path/'results.json').write_text(json.dumps(result[tag],indent=2)+'\n')
    (root/'scenes.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
