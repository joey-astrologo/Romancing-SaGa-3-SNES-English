"""Reproduce the failed combined replay and isolate the source of the timing change."""
from . import lobelia as l, kalmia_check as k
from .fennel_preview import header, pic
from .remaster import check

ROOT = l.ROOT/'diagnosis'
PAIRS = {'jasmine':'f4321048410dd8fe92a7b37d9866bd314080abcf7efd728dcd5ea71adc177c0d',
         'hibiscus':'56b2a42ab5cf5819932a0dd6b4b091ffd3c98eb42ce8bb4a3e264222a3b6e8df'}


def variant(name):
    base = l.iris_stage.approved()
    layers = l.layers(base)
    if name == 'hibiscus':
        # Remove the independent Jasmine changes from the preserved failed cartridge.
        original = (l.REJECTED/'test.sfc').read_bytes()
        check(l.r.sha(original)==l.REJECTED_SHA, 'Wrong rejected candidate')
        cart = l.yew.join(original,original,[(pc,base[pc:pc+len(b)]) for pc,b in layers['jasmine']])
    else:
        cart = l.yew.join(base,base,layers['kalmia']+layers[name])
    check(l.r.sha(cart)==PAIRS[name],'Wrong isolation image')
    return cart


def early_miss():
    """A second rejected hook changed the earlier B6C dialogue, missing the inn."""
    tape,shots = k.t.inputs('cold',True)
    old = k.read(k.ROOT/'trial',k.t.SHA,tape,shots,0)
    trial = k.read(l.SECOND/'short',l.SECOND_SHA,tape,[20281,39800],0)
    starts = [next(i for i,(x,y) in enumerate(zip(old,trial)) if x[j]!=y[j]) for j in (13,1,2)]
    check(starts==[17368,19651,22299] and trial[17368][1]=='B6C' and
          old[19651][1]=='8BE' and trial[19651][1]=='43D','Unexpected second failure')
    return starts


def restored():
    folder = l.FINAL/'yarmouth'
    frames = k.joined(folder,l.read())
    check((folder/'trial/field.tsv').read_bytes()==(k.ROOT/'trial/field.tsv').read_bytes(),
          'Changed memory at the inn or in Yarmouth')
    return frames


def verify():
    tape,shots = k.t.inputs('cold',True)
    old = k.ROOT/'trial'
    first = l.REJECTED/'yarmouth/trial'
    rows = k.read(old,k.t.SHA,tape,shots,0)
    trial = k.read(first,l.REJECTED_SHA,tape,shots,0)
    check(len(rows)==len(trial)==54350,'Incomplete Yarmouth run')
    for n in k.t.PANELS:
        check((old/f't{n}.png').read_bytes()==(first/f't{n}.png').read_bytes(),'Changed dialogue')
    starts = [next(i for i,(x,y) in enumerate(zip(rows,trial)) if x[j]!=y[j]) for j in (13,12,9,1)]
    check(starts==[20281,50255,50321,53273] and trial[20281][1]=='8DF' and
          trial[53273][1]=='B40' and rows[54162][1]=='B40','Unexpected original failure')
    check(k.joined(ROOT/'jasmine',variant('jasmine'))==54350,'Jasmine changed the replay')
    pair = k.read(ROOT/'hibiscus/trial',l.r.sha(variant('hibiscus')),tape,shots,0)
    check(all(x[:13]==y[:13] for x,y in zip(pair,trial)),'Could not reproduce Hibiscus failure')
    return starts


def gallery():
    parts = [header('The fight after the shop','REGRESSION').replace('FENNEL','LOBELIA'),
             '''<aside>Rejected trial · f2a03e1d. The first version of the government funds display
             changed the timing of an unrelated conversation. Keep this recording as a regression case.</aside>
             <p>Both replays start at power-on. They use the same inputs and English dialogue.
             All 33 speech captures agree. The first memory difference appears at frame 20,281 during
             the inn event. The battle clock changes at 50,255 and the random number sequence diverges
             at 50,321. The defeat starts 889 frames earlier in the trial.</p>
             <p>Adding only the five palace commands to the English shop scenes preserved the reference
             across all 54,350 frames. Adding only the government panel reproduced the early defeat.</p>''']
    for n,title in [(42890,'The laugh outside the shop'),(50020,'The last line'),(51500,'During the battle'),
                    (53300,'An early fade')]:
        parts.append(f'<h2>{title} · {n:,}</h2><section>'+
                     pic(ROOT,k.ROOT/f'trial/t{n}.png','Reference · Kalmia')+
                     pic(ROOT,l.REJECTED/f'yarmouth/trial/t{n}.png','Rejected · first combination')+'</section>')
    parts.append('''<h2>Second attempt · the inn</h2>
        <p>An earlier branch kept the inn code fast but delayed a palace name lookup.
        The replay missed the innkeeper at 19,651. These two screenshots are from the same button press sequence.</p>
        <section>'''+pic(ROOT,l.SECOND/'short/t20281.png','Second attempt · missed conversation')+
        pic(ROOT,l.SECOND/'short/t39800.png','Second attempt · later location')+'''</section>
        <h2>Verified repair</h2><p>The revised number display preserves the earlier lookup.
        The usual inn path once again takes 132 master clocks. Every recorded memory digest,
        input, event and fight result now agrees across 54,350 frames.</p><section>'''+
        pic(ROOT,k.ROOT/'trial/t53300.png','Reference · frame 53,300')+
        pic(ROOT,l.FINAL/'yarmouth/trial/t53300.png','Repaired · frame 53,300')+'</section>')
    return '\n'.join(parts+['</main></html>'])


if __name__=='__main__':
    print(verify(), early_miss(), restored())
    (ROOT/'index.html').write_text(gallery())
