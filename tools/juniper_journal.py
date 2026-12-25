"""Restore all 41 event selectors on the 4 MiB Juniper cartridge."""
from . import juniper_preview as j, sycamore_events as events, relocation, latest
from .remaster import check

r=j.r
ROOT=r.WORK/'juniper-journal'
ROM='RS3-English-Juniper-Events.sfc'
IPS='RS3-JP-v1.1-to-English-Juniper-Events.ips'
SHA='dca88422335106fa7f6188bb6ce89d400d983aabc36f47530dab8e0e3dbbbe1e'


def repaired(parent):
    rom,before,report,*rest=parent
    check(r.sha(before)==report['sha256']==j.SHA and r.sha(rom)==r.HASHES['japanese'],'Expected standard Juniper')
    after=events.apply(before)
    check(r.sha(after)==SHA and after[events.TABLE:events.END]==rom[events.TABLE:events.END],
          'Unexpected journal repair')
    j.rowan_audit.audit(after)
    # Retain each earlier IPS range, except the retired column. The last
    # dictionary region grows by eleven bytes. Re-audit all gaps against Rev 1.
    spans=[]
    for row in report['spans']:
        start=int(row['offset'],16)
        end=start+row['size']
        if start==relocation.HEADER:
            continue
        if start<=events.COLUMN<end:
            check(start==events.COLUMN and end>=events.COLUMN+14,'Misaligned column')
            start+=14
        if start<=events.LAST<end:
            check(end==events.LAST+14,'Unexpected FD tail')
            end=events.DEST[events.COLUMN]+14
        if end>start:
            spans.append((start,after[start:end]))
    stop=int(report['events']['401']['end'],16)-relocation.BUS
    result=relocation.audit_spans(rom,after,spans,stop)
    patch=latest.ips(after,result['spans'])
    check(latest.apply(rom,patch)==after,'Juniper Events IPS mismatch')
    updated=dict(report,journal_parent=j.SHA,ips=r.sha(patch))
    for key in ('sha256','checksum','changed_bytes','spans'):
        updated[key]=result[key]
    return rom,after,updated,*rest


def source():
    base=(latest.DEST/j.ROM).read_bytes()
    check(r.sha(base)==j.SHA,'Unexpected preview source')
    image=events.apply(base)
    check(r.sha(image)==SHA,'Unexpected preview correction')
    return image


def lists(root,image):
    check(r.sha(image)==SHA,'Unexpected list candidate')
    def run(job):
        key,_,script,last=job
        j.spell_menu.capture(root/key,image,script=script,last=last,tavern_hold=5850)
    with j.ThreadPoolExecutor(2)as pool:
        list(pool.map(run,j.brook_preview.LISTS))


PATCH='860791230ea70e163b1ed825fc7c4c05640da41d09098a0c378206f0a33e66f7'


def player_replay(root,image):
    check(r.sha(image)==SHA,'Wrong player import candidate')
    (root/'names').mkdir()
    j.name_entry.save_trial(root/'names',image,english=True)
    j.player_check.run(root,j.command_preview.builds()[1][1],image,field=True,english=True,tavern_hold=5850)


def save_replay(root,image):
    check(r.sha(image)==SHA,'Wrong journal build')
    parent=j.rowan_build.build()
    commands=j.command_preview.builds()[1][1]
    j.slot_check.capture(root/'saves',parent,(parent[0],image),3,j.VERSIONS)
    j.slot_check.mixed(root,image,commands,j.VERSIONS[1])


def check_lists(root,parent,image):
    check(r.sha(parent)==j.SHA and r.sha(image)==SHA,'Wrong menu versions')
    return j.skill_strips.compare_lists(root,image,parent,j.brook_preview.LISTS,
                                       {k:r.WORK/'juniper2'/k for k,*_ in j.brook_preview.LISTS})


def play(root,image):
    check(r.sha(image)==SHA,'Unexpected play route')
    with j.ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(j.forest.capture,root/'forest'/hero,image,hero,'wait') for hero in j.forest.HOLD]
        for job in jobs:
            job.result()
    return check_play(root)


def check_play(root):
    result={}
    for hero in j.forest.HOLD:
        before=r.WORK/'juniper2/forest/juniper'/hero
        after=root/'forest'/hero
        a,b=[j.forest.read(p,sha,hero,'wait') for p,sha in ((before,j.SHA),(after,SHA))]
        check(a==b,'Changed story flags, inventory or battle '+hero)
        files=[*before.glob('*.png'),before/'core.json']
        for path in files:
            check(path.read_bytes()==(after/path.name).read_bytes(),'Changed '+hero+'/'+path.name)
        result[hero]=dict(frames=len(a)//j.forest.SIZE,screens=len(files)-1)
    return result


def check_journal():
    """The Japanese route is the oracle for list contents, including the unused conditions."""
    base=events.ROOT/'juniper-full'
    jp=events.ROOT/'reference'
    results=[]
    for kind,original,n in (('trial','normal',1),('many','many',18)):
        before,after=jp/original,base/kind
        for path,digest in ((before,r.HASHES['japanese']),(after,SHA)):
            check((path/'image.sha256').read_text().strip()==digest,'Wrong journal recording')
        left,right=map(r.read_trace,(before,after))
        check(left==right and left[-1][0]==(9160 if n==1 else 9840),'Changed native journal trace')
        check(len([v for v in right if v[1]=='read'])==8,'Unexpected dictionary reads')
        data=(after/'rows.bin').read_bytes()
        check(len(data)==2*n and data==(before/'rows.bin').read_bytes(),'Incorrect journal entry')
        check(data[:2]==b'\x00\x01' and (data[20:22]==b'\x0d\x0d' if n==18 else True),
              'Wrong Godwin or Maximus row')
        for frame in range(8400,8880 if n==1 else 9480,60):
            filename=f'{frame}.png'
            check((before/filename).read_bytes()==(after/filename).read_bytes(),'Wrong row '+filename)
        for path in before.glob('*.bin'):
            check(path.read_bytes()==(after/path.name).read_bytes(),'Changed progress '+path.name)
        results.append(dict(rows=n,states=sum(k=='state' for _,k,_ in right)))
    control=base/'control'
    check((control/'image.sha256').read_text().strip()==j.SHA and
          (control/'rows.bin').read_bytes()==bytes.fromhex('00010d0d'),'Missing negative control')
    for path in control.glob('*.bin'):
        if path.name!='rows.bin':
            check(path.read_bytes()==(base/'trial'/path.name).read_bytes(),'Unrelated player change')
    return results


def verify(root,parent,trial,rowan):
    image=trial[1]
    check(r.sha(image)==SHA and (root/'test.sfc').read_bytes()==image and trial[2]['ips']==PATCH,
          'Wrong journal cartridge or patch')
    check(latest.apply(trial[0],latest.ips(image,trial[2]['spans']))==image,'IPS round trip')
    tested=dict(sha256=SHA,ips=PATCH,records=check_journal(),
                journal=events.verify(events.ROOT/'juniper-full',parent[1],image),play=check_play(root),
                lists=check_lists(root,parent[1],image))
    j.name_entry.verify_save(root/'names')
    tested['imports']=j.player_check.verify(root,image,version='juniper')
    tested['saves']=j.slot_check.verify(root,rowan,trial,j.command_preview.builds()[1][1],j.VERSIONS)
    return tested


def publish_local(root,*,export=False):
    import json
    rowan,_,parent=j.builds()
    trial=repaired(parent)
    result=verify(root,parent,trial,rowan)
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    if export:
        for name,digest in ((ROM,SHA),(IPS,PATCH)):
            path=latest.DEST/name
            check(not path.exists()or r.sha(path.read_bytes())==digest,'Conflicting file '+name)
        latest.export(*trial[:3],rom_name=ROM,patch_name=IPS)
        check(latest.apply(trial[0],(latest.DEST/IPS).read_bytes())==
              (latest.DEST/ROM).read_bytes()==trial[1],'Wrong installed pair')
    return result


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    print(publish_local(ROOT,export=args.preview))
