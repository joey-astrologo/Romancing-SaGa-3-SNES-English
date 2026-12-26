"""Controller-only rescue and return. Verify the handoff from each Muse visit."""
from . import gon_run as u, anemone_check as old
from .remaster import check

a,r=old.a,u.r
SCENES=[(155427,155559,'B45'),(158826,158957,'B45'),(159484,160216,'57D'),
        (164396,164528,'B45'),(168573,169374,'57C')]


def lettering(folder):
    first=(96,135,a.LINES[52726])
    reply=(96,39,a.LINES[52731])
    sob=[(96,135,a.LINES[52739]),(112,135,a.LINES[52741][:1]),(96,151,a.LINES[52741][1:])]
    for t,items in [(159646,[first]),(159826,[first,reply]),(160006,[*sob,reply]),
                    (160186,[*sob,(96,39,a.ANSWERS[1])])]:
        old.ink(folder,t,items)
    for t,page in zip((168850,169030,169210),a.THANKS):
        old.ink(folder,t,[(48,55,page)])


def verify(root,parent,trial):
    rows=[]
    folders=[]
    tape=u.inputs()
    for key,sha in [('base',parent),('trial',trial)]:
        prior=root/'muse/walk'/key
        folder=root/'journey'/key
        folders.append(folder)
        lines=old.kc.read(folder,sha,tape,u.SHOTS,u.ENTRY)
        def ram(t):
            return (folder/f'w{t}.bin').read_bytes()
        initial=(prior/f'w{u.ENTRY}.bin').read_bytes()
        check(prior.with_suffix('.keys').read_bytes()[:u.ENTRY]==tape[:u.ENTRY] and
              r.sha(initial)==lines[0][13] and initial[0xf4c5]==0x46 and initial[0xf319]==2
              and lines[0][11]=='2620','Wrong dungeon start')
        check([int(x[0])for x in lines if x[7]=='1']==
              [t for lo,hi,n in SCENES for t in range(lo,hi)]and
              all(lines[lo-u.ENTRY][1]==n for lo,hi,n in SCENES),'Changed victories or dialogue timing')
        boy=ram(159479)
        check(boy[0xda12:0xda14]==a.h('057d') and boy[0xf4be]==1 and boy[0xf4c5]==0x46
              and lines[159479-u.ENTRY][2:5]==['01E','432','193'],'Wrong encounter with Gon')
        check(ram(160366)[0xf4c5]==0x47 and ram(169210)[0xf4c5]==0x47 and
              ram(u.END-1)[0xf4c5]==0x48 and ram(u.END-1)[0xf319]==1 and
              lines[-1][1:5]==['B3A','010','120','288'] and lines[-1][11]=='2624','Wrong gate outcome')
        rows.append(lines)
    old.compare(rows)
    for x,y in zip(*rows):
        check(x[8]==y[8] and (x[5:7]==y[5:7] or
              x[5:7]+y[5:7]==['44749F','749F','4F94F4','94F4']),'Unexpected script pointer')
    left,right=folders
    for t in [*u.SHOTS,u.END]:
        name=f't{t}.png'
        check((left/name).read_bytes()==(right/name).read_bytes(),'Changed journey image '+name)
    lettering(right)
    # Three consecutive tilemap row addresses from the preceding scene.
    for t in [i for i in u.SHOTS if i>=160006]+[u.END-1]:
        x,y=[(d/f'w{t}.bin').read_bytes()for d in folders]
        check(x[:0xd502]==y[:0xd502] and x[0xd508:]==y[0xd508:]and
              x[0xd502:0xd508]+y[0xd502:0xd508]==a.h(
                  'ac23ec232c24 ec232c246c24' if t==160006 else '6c23ac23ec23 ac23ec232c24'),
              'Changed memory after Gon')
    return dict(ticks=len(rows[1]),captures=len(u.SHOTS)+1,panels=7,battles=3,aurums=2624)
