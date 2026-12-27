"""Private training guide, army drills and menu comparison."""
from . import checkpoint,tank_scene,training as u,training_check as tests
base,r=u.base,u.r
ROOT=r.WORK/'meadowsweet'
SHA='6b0cc9f57e56720607c1f920ce2940e47b0c18953aee7b3a980b3c5fddba13dd'


def read():
    return checkpoint.staged('Meadowsweet',SHA)


def review(cart):
    proof=tests.verify(cart)
    proof['tank_samples']=tank_scene.verify(cart)
    before=base.read()
    body="""<h2>The three routes</h2>
    <aside>Assisted Mesen comparison. The soldier’s interaction runs in Julian’s opening scene.
    The flags and location are test fixtures. The game handles the choices and page turns.</aside>
    <p>The four selections match Snowdrop on frames 1,372, 1,396, 1,420 and 1,444.
    The Steam guide gives the footmen their own pause. Press A to turn each page.
    The second Japanese page appears twice below to show both parts.</p>
    <p>The cards have about two seconds each. A longer trial changed the starting formation
    animation. The version here starts the first drill on the same frame, with exactly the
    same picture 300 frames later. A separate run skips the fighting to check the next
    two cards and their battle calls. Full training outcomes remain for Phase 7.</p>"""
    body+='''<p>The two bonus comparisons at the bottom use Japanese v1.1 on the left.
    Both tank entrances run as scripted battles. There was no text to replace in the sampled
    images. All 17 screen pairs and the two map return times match.</p>'''
    shots=[]
    def add(label,pick,k,new=None):
        shots.append((label,u.folder(before,pick)/(k+'.png'),u.folder(cart,pick)/((new or k)+'.png')))
    add('Training Guide · four choices',2,'menu')
    for i,(old,label) in enumerate([(1,'Regrouping'),(2,'Heavy infantry and mounted knights'),
                                    (2,'Footmen'),(3,'Your command')],1):
        add(f'Guide {i} of 4 · '+label,2,'page'+str(old),'page'+str(i))
    for i,(label,hold) in enumerate(zip(('North · goblins','South · zombies','Rendezvous · unidentified enemies'),u.HOLDS),1):
        add(f'{label} · {2*hold/60:.2f} s wait',0,'card'+str(i))
    add('First drill · 300 frames after launch','battle','formation')
    for i,(name,*_) in tank_scene.ROUTES.items():
        shots.append((name+' · tank entrance, Japanese v1.1 and Meadowsweet',
                      tank_scene.folder(r.rom_bytes(),i)/'120.png',tank_scene.folder(cart,i)/'120.png'))
    return 'Army training',body,shots,[('Notes',r.ROOT/'docs/meadowsweet.md'),
            ('Progress',r.WORK/'cumin/progress.html')],proof


if __name__=='__main__':
    print(checkpoint.publish('Meadowsweet',ROOT,base,u.changes,SHA,review))
