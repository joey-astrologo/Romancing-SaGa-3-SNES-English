"""Private Phase 7A audit of the exact Blackberry release. No ROMs or recordings written."""
from collections import Counter
import json
from . import (battle_inventory,blackberry,cartridge_audit,field_lettering,menu_inventory,
               menu_formation_help,menu_objectives,phase4,story_images,translation_sources)
from .remaster import check

r=blackberry.r
ROOT=r.WORK/'phase7a'


def verify_patch(cart,proof,ips):
    check(r.sha(cart)==proof['sha256']==blackberry.SHA and r.sha(ips)==proof['patch'],
          'Blackberry release identity')
    check(blackberry.checkpoint.patch.apply(r.rom_bytes(),ips)==cart,'Staged IPS does not reproduce ROM')


def systems(cart):
    proof=blackberry.audit(blackberry.base.read(),cart)
    ips=blackberry.checkpoint.patch.latest.DEST/'RS3-JP-v1.1-to-English-Blackberry-ExHiROM.ips'
    verify_patch(cart,proof['build'],ips.read_bytes())
    pools=cartridge_audit.survey(cart)
    menu_rows=[]
    menus=menu_inventory.inventory(cart,source_rows=menu_rows)
    for module in (menu_formation_help,menu_objectives):
        for pc,_,data in module.changes(module.base.read()):
            check(cart[pc:pc+len(data)]==data,f'Changed {module.__name__} at {pc:06X}')
    combat=battle_inventory.audit(cart)
    assets=phase4.rebuild(phase4.starflower.read(),installed=cart)
    ending=json.loads((blackberry.ROOT/'ending/results.json').read_text())
    check(ending['sha']==r.sha(cart) and ending['ending']==proof['ending'],'Ending evidence mismatch')
    checks=dict(pools=len(pools),battle=len(combat['directory']),army=len(combat['army_messages']),
                catalogs=list(combat['catalogs']),assets=assets['assigned_bytes'],credits=ending['credits'],
                native=sum(row['glyphs'] for row in proof['native'].values()),
                quests=sum(map(len,proof['scope']['quests'].values())))
    return dict(release=proof,checks=checks,menus=menus,labels=menu_rows)


def audit():
    cart=story_images.BLACKBERRY.read()
    result=systems(cart)
    references={}
    texts,lettering=field_lettering.read(cart,references=references)
    rows=translation_sources.compare(cart,texts,references)
    result.update(lettering=lettering,rows=rows,summary=dict(Counter(row['status'] for row in rows)))
    return result


def main():
    from . import translation_report
    result=audit()
    page=translation_report.render(result)
    ROOT.mkdir(exist_ok=True,parents=True)
    (ROOT/'audit.json').write_text(json.dumps(result,ensure_ascii=False)+'\n')
    (ROOT/'index.html').write_text(page)
    print(result['summary'],ROOT/'index.html')


if __name__=='__main__':
    main()
