"""Report separately on the playable trial and the latest emulator evidence."""
import json
from importlib import import_module
import re
from . import cumin as c, field_progress, project_progress, story_map, sorrel_audit
from .marjoram_progress import counts, STYLE, pic
from .remaster import check

r,root=c.r,c.FINAL
TRACKER=story_map.ROOT/'cumin'
TOTALS=(484,165,96,158)


def audit(data):
    rows=sorrel_audit.classify(data,c.read(),digest=c.SHA,expected=(2,19,41),text={'85D':44,'BE0':4})
    before=json.loads(sorrel_audit.LEDGER.read_text())
    def watched(events):
        return {(e['event'],name)for e in events for name in e['seen']}
    a,b=map(watched,(before['events'],data['events']))
    check(a-b=={('B74','katarina')} and b-a=={(e,'khalid')for e in ('488','48C','491')},'Unexplained route change')
    return rows


def tracker():
    check(json.loads((root/'results.json').read_text())['sha256']==c.SHA,'Wrong comparison')
    for name in ('selector/lookups.tsv','markers53/routes.bin'):
        folders=(root,root/'palace',c.ROOT/'julian',c.ROOT/'home')
        check(len({(d/name).read_bytes() for d in folders})==1 and
              all((d/name).with_name('sha256.txt').read_text().strip()==c.SHA for d in folders),'Mixed routing')
    for name in ('address.bin','field.tsv','battle.tsv','entry.bin'):
        check((root/'palace/trial'/name).read_bytes()==(c.ROOT/'julian/palace'/name).read_bytes(),'Different pub approach')
    check((root/'clue/edit/cold/field.tsv').read_bytes()==(c.ROOT/'home/clue/cold/field.tsv').read_bytes(),
          'Detached doorstep follow-up')
    story_map.write(root,root/'extra',c.SHA,'Cumin',throne=True,audience='cumin',palace=root/'palace')
    data=json.loads((TRACKER/'records.json').read_text())
    rows=audit(data)
    check(counts('cumin')[0]==TOTALS,'Different coverage')
    (TRACKER/'audit.json').write_text(json.dumps(rows,indent=2)+'\n')


def render(*, ledger=None, history=None):
    builds={k:counts(k)for k in ('nutmeg','parsley','rosemary','chervil','sorrel','cumin')}
    proof=json.loads((root/'extended.json').read_text())
    check(proof['sha256']==c.SHA and proof['spells']['summary']['distinct']==42 and
          proof['boot']['saves']['reloads']==27 and sum(row['pairs']for row in proof['exits'].values())==360,
          'Different extended test results')
    check(builds['cumin'][0]==TOTALS and builds['chervil'][0]==(470,160,91,154),'Different coverage totals')
    check(c.v.c.read()==(r.WORK/'chervil-hardware/RS3-Chervil-ExHiROM.sfc').read_bytes(),'Wrong playable build')
    sisters=json.loads((r.WORK/'cumin-sisters/paired/results.json').read_text())
    thomas=json.loads((r.WORK/'cumin-thomas/paired/results.json').read_text())
    check(thomas['parent']==c.SHA and sisters['parent']==thomas['sha256'] and
          len(thomas['cases'])==16 and len(sisters['cases'])==96 and sisters['windows']==672,
          'Missing pub study')
    travel=json.loads((r.WORK/'cumin-travel/final/results.json').read_text())
    check(travel['parent']==sisters['sha256'] and len(travel['voices'])==80 and len(travel['choices'])==34
          and travel['english']==106,'Missing travel study')
    walks=json.loads((r.WORK/'cumin-walk/results.json').read_text())
    check(walks['sha256']==travel['sha256'] and walks['parent']==c.SHA and
          [walks[h]['windows'] for h in ('thomas','sarah','ellen')]==[11,7,9],'Missing controller comparisons')
    from . import caraway_check as commands
    battle=json.loads((commands.root/'results.json').read_text())
    check(battle['parent']==travel['sha256'] and battle['sha256']==commands.q.SHA
          and commands.gallery(battle)==(commands.root/'index.html').read_text(),'Different command report')
    from . import chive_check as bow
    joined=json.loads((bow.root/'results.json').read_text())
    check(bow.gallery(joined)==(bow.root/'index.html').read_text(),'Different bow report')
    from . import mint_check as mint
    menus=json.loads((mint.root/'results.json').read_text())
    check(menus['parent']==joined['sha256'] and mint.gallery(menus)==(mint.root/'index.html').read_text(),
          'Different five-cell bow trial')
    from . import carob_check as pub
    visits=json.loads((pub.ROOT/'results.json').read_text())
    check(visits['parent']==menus['sha256'] and visits['records']==list(pub.c.LINES) and
          pub.gallery(visits)==(pub.ROOT/'index.html').read_text(),'Different Carob trial')
    from . import pepper_check as ellen
    replies=json.loads((ellen.ROOT/'results.json').read_text())
    check(replies['parent']==visits['sha256'] and replies['records']==list(ellen.p.LINES)
          and ellen.gallery(replies)==(ellen.ROOT/'index.html').read_text(),'Different Pepper trial')
    from . import pepper_walk_check as julian
    cold=json.loads((julian.root/'results.json').read_text())
    check(cold['sha256']==replies['sha256'] and julian.gallery(cold)==(julian.root/'index.html').read_text(),
          'Different Julian route evidence')
    from . import sumac_check as sumac
    offers=json.loads((sumac.ROOT/'results.json').read_text())
    check(offers['parent']==replies['sha256'] and offers['records']==sumac.s.RECORDS and
          sumac.gallery(offers)==(sumac.ROOT/'index.html').read_text(),'Different Sumac evidence')
    from . import lovage_check as lovage
    visits_ellen=json.loads((lovage.ROOT/'results.json').read_text())
    check(visits_ellen['parent']==offers['sha256'] and visits_ellen['records']==list(lovage.l.LINES) and
          lovage.gallery(visits_ellen)==(lovage.ROOT/'index.html').read_text(),'Different Lovage evidence')
    from . import savory_check as savory
    table=json.loads((savory.ROOT/'results.json').read_text())
    check(table['parent']==visits_ellen['sha256'] and table['records']==savory.s.RECORDS and
          savory.gallery(table)==(savory.ROOT/'index.html').read_text(),'Different Savory evidence')
    from . import chicory_check as chicory
    palace=json.loads((chicory.ROOT/'results.json').read_text())
    check(palace['parent']==table['sha256'] and palace['records']==list(chicory.c.PAGES) and
          chicory.gallery(palace)==(chicory.ROOT/'index.html').read_text(),'Different Chicory evidence')
    from . import borage_check as borage
    guards=json.loads((borage.ROOT/'results.json').read_text())
    check(guards['parent']==palace['sha256'] and guards['records']==borage.b.RECORDS and
          borage.gallery(guards)==(borage.ROOT/'index.html').read_text(),'Different guard evidence')
    from . import cress_check as cress
    kitchen=json.loads((cress.ROOT/'results.json').read_text())
    check(kitchen['parent']==guards['sha256'] and kitchen['records']==cress.c.RECORDS and
          cress.gallery(kitchen)==(cress.ROOT/'index.html').read_text(),'Different kitchen evidence')
    from . import salsify_check as salsify
    seat=json.loads((salsify.ROOT/'results.json').read_text())
    check(seat['parent']==kitchen['sha256'] and seat['records']==salsify.p.RECORDS and
          salsify.gallery(seat)==(salsify.ROOT/'index.html').read_text(),'Different throne evidence')
    from . import mallow_check as mallow
    throne=json.loads((mallow.ROOT/'results.json').read_text())
    check(throne['parent']==seat['sha256'] and throne['records']==mallow.m.RECORDS and
          mallow.gallery(throne)==(mallow.ROOT/'index.html').read_text(),'Different throne branches')
    from . import clover_check as clover
    corridor=json.loads((clover.ROOT/'results.json').read_text())
    check(corridor['parent']==throne['sha256'] and corridor['records']==clover.c.RECORDS and
          clover.gallery(corridor)==(clover.ROOT/'index.html').read_text(),'Different Katarina evidence')
    from . import poppy_check as poppy
    gear=json.loads((poppy.ROOT/'results.json').read_text())
    check(gear['parent']==corridor['sha256'] and gear['records']==poppy.p.RECORDS and
          poppy.gallery(gear)==(poppy.ROOT/'index.html').read_text(),'Different gear evidence')
    from . import iris_check as iris
    speech=json.loads((iris.ROOT/'results.json').read_text())
    check(speech['parent']==gear['sha256'] and iris.gallery(speech)==(iris.ROOT/'index.html').read_text(),
          'Different nested speech evidence')
    from . import lilac_check as lilac
    key=json.loads((lilac.ROOT/'results.json').read_text())
    check(key['parent']==speech['sha256'] and key['records']==lilac.q.RECORDS and
          lilac.gallery(key)==(lilac.ROOT/'index.html').read_text(),'Different dungeon evidence')
    from . import lotus_check as lotus
    meeting=json.loads((lotus.ROOT/'results.json').read_text())
    check(meeting['parent']==key['sha256']and meeting['sha256']==lotus.SHA and meeting['records']==lotus.q.RECORDS and
          lotus.gallery(meeting)==(lotus.ROOT/'index.html').read_text(),'Different reunion evidence')
    from . import peony_check as peony
    commands3=json.loads((peony.ROOT/'results.json').read_text())
    check(commands3['parent']==meeting['sha256']and commands3['sha256']==peony.SHA and
          peony.gallery(commands3)==(peony.ROOT/'index.html').read_text(),'Different command evidence')
    from . import orchid_check as orchid
    speech=json.loads((orchid.ROOT/'results.json').read_text())
    check(speech['parent']==commands3['sha256'] and orchid.gallery(speech)==(orchid.ROOT/'index.html').read_text(),
          'Different speech evidence')
    from . import azalea_check as azalea
    last_words=json.loads((azalea.ROOT/'results.json').read_text())
    check(last_words['parent']==speech['sha256'] and azalea.gallery(last_words)==(azalea.ROOT/'index.html').read_text(),
          'Different last-attacker evidence')
    from . import cumin_thomas, cumin_sisters, cumin_travel
    data=json.loads((TRACKER/'records.json').read_text())
    check(data['sha256']==c.SHA, 'Wrong field tracker')
    base=field_progress.Coverage.from_tracker(data)
    pepper=base.extend(
        ((0x489,),cumin_thomas.PAGES), (cumin_sisters.NATIVE,cumin_sisters.PAGES),
        (cumin_travel.NATIVE,(50600,50658)), (pub.c.NATIVE,visits['records']),
        (ellen.p.NATIVE,replies['records']))
    current=pepper.extend(
        (sumac.s.NATIVE,offers['records']), (lovage.l.NATIVE,visits_ellen['records']),
        (savory.s.NATIVE,table['records']), (chicory.c.NATIVE,palace['records']),
        (borage.b.NATIVE,guards['records']), (cress.c.NATIVE,kitchen['records']),
        (salsify.p.NATIVE,seat['records']), (mallow.m.NATIVE,throne['records']),
        (clover.c.NATIVE,corridor['records']), (poppy.p.NATIVE,gear['records']),
        (lilac.q.NATIVE,key['records']), (lotus.q.NATIVE,meeting['records']))
    from . import iris_report
    pilot=iris_report.evidence()
    joined=current.extend((pilot['dialogue']['events'],pilot['dialogue']['records']),
                          (pilot['menu_events'],pilot['menu_ids']))
    check(pepper.totals()==(511,177) and current.totals()==(601,219) and joined.totals()==(668,237),
          'Unexpected historical checkpoint totals')
    from . import lobelia_report
    release=lobelia_report.evidence()
    latest=joined.extend(*[(release[key]['events'],release[key]['records']) for key in ('dialogue','menu')])
    check(latest.totals()==(710,241), 'Unexpected Lobelia coverage')
    from . import primrose_report
    verified=primrose_report.evidence()
    primrose=latest.extend(*[(batch['events'],batch['records']) for batch in verified['fields']])
    check(primrose.totals()==(742,248),'Unexpected Primrose coverage')
    from . import rosehip_report
    recent=rosehip_report.evidence()
    rosehip=primrose.extend(*[(batch['events'],batch['records']) for batch in recent['fields']])
    check(rosehip.totals()==(778,265),'Unexpected Rosehip coverage')
    from . import redbud_report
    newest=redbud_report.evidence()
    redbud=rosehip.extend(*[(batch['events'],batch['records']) for batch in newest['fields']])
    check(redbud.totals()==(832,293),'Unexpected Redbud coverage '+str(redbud.totals()))
    from . import verbena_report
    accepted=verbena_report.evidence()
    verbena=redbud.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    check(verbena.totals()==(849,303),'Unexpected Verbena coverage')
    from . import sundew_report
    accepted=sundew_report.evidence()
    sundew=verbena.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    check(sundew.totals()==(882,325),'Unexpected Sundew coverage')
    from . import jonquil_report
    accepted=jonquil_report.evidence()
    jonquil=sundew.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    check(jonquil.totals()==(903,333),'Unexpected Jonquil coverage')
    from . import crocus_report
    accepted=crocus_report.evidence()
    crocus=jonquil.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    check(crocus.totals()==(918,334),'Unexpected Crocus coverage')
    from . import heather_report
    accepted=heather_report.evidence()
    heather=crocus.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    check(heather.totals()==(932,339),'Unexpected Heather coverage')
    from . import aster_report
    accepted=aster_report.evidence()
    aster=heather.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    check(aster.totals()==(940,341),'Unexpected Aster coverage')
    from . import petunia_report
    accepted=petunia_report.evidence()
    petunia=aster.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    check(petunia.totals()==(942,342),'Unexpected Petunia coverage')
    from . import anemone_report
    accepted=anemone_report.evidence()
    anemone=petunia.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    check(anemone.totals()==(949,345),'Unexpected Anemone coverage')
    from . import nigella_report
    accepted=nigella_report.evidence()
    nigella=anemone.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    check(nigella.totals()==(974,356),f'Unexpected Nigella coverage {nigella.totals()}')
    from . import lavatera_report, flax_report, calendula_report, alyssum_report, carnation_report, delphinium_report, periwinkle_report, dianthus_report, fuchsia_report, geranium_report, violet_report, daisy_report, acacia_report, moss_report, purslane_report, tamarind_report, hyssop_report, gentian_report, cardoon_report, cassava_report, cherimoya_report, pomelo_report, chamomile_report
    accepted=lavatera_report.evidence()
    lavatera=nigella.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=flax_report.evidence()
    flax=lavatera.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=calendula_report.evidence()
    calendula=flax.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=alyssum_report.evidence()
    alyssum=calendula.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=carnation_report.evidence()
    carnation=alyssum.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=delphinium_report.evidence()
    delphinium=carnation.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=periwinkle_report.evidence()
    periwinkle=delphinium.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=dianthus_report.evidence()
    dianthus=periwinkle.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=fuchsia_report.evidence()
    fuchsia=dianthus.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=geranium_report.evidence()
    geranium=fuchsia.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=violet_report.evidence()
    violet=geranium.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=daisy_report.evidence()
    daisy=violet.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=acacia_report.evidence()
    acacia=daisy.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=moss_report.evidence()
    moss=acacia.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=purslane_report.evidence()
    purslane=moss.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=tamarind_report.evidence()
    tamarind=purslane.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=hyssop_report.evidence()
    hyssop=tamarind.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=gentian_report.evidence()
    gentian=hyssop.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=cardoon_report.evidence()
    cardoon=gentian.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=cassava_report.evidence()
    cassava=cardoon.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=cherimoya_report.evidence()
    cherimoya=cassava.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=pomelo_report.evidence()
    pomelo=cherimoya.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    accepted=chamomile_report.evidence()
    chamomile=pomelo.extend(*[(batch['events'],batch['records']) for batch in accepted['fields']])
    check(chamomile.totals()==(1418,550),f'Unexpected Chamomile coverage {chamomile.totals()}')
    check(pomelo.totals()==(1409,547),f'Unexpected Pomelo coverage {pomelo.totals()}')
    check(cherimoya.totals()==(1391,532),f'Unexpected Cherimoya coverage {cherimoya.totals()}')
    check(cassava.totals()==(1386,530),f'Unexpected Cassava coverage {cassava.totals()}')
    check(cardoon.totals()==(1363,518),f'Unexpected Cardoon coverage {cardoon.totals()}')
    check(gentian.totals()==(1363,518),f'Unexpected Gentian coverage {gentian.totals()}')
    check(hyssop.totals()==(1351,514),f'Unexpected Hyssop coverage {hyssop.totals()}')
    check(tamarind.totals()==(1342,510),f'Unexpected Tamarind coverage {tamarind.totals()}')
    check(purslane.totals()==(1326,498),f'Unexpected Purslane coverage {purslane.totals()}')
    check(moss.totals()==(1311,487),f'Unexpected Moss coverage {moss.totals()}')
    check(acacia.totals()==(1268,485),f'Unexpected Acacia coverage {acacia.totals()}')
    check(daisy.totals()==(1235,464),f'Unexpected Daisy coverage {daisy.totals()}')
    check(violet.totals()==(1228,461),f'Unexpected Violet coverage {violet.totals()}')
    check(geranium.totals()==(1216,456),f'Unexpected Geranium coverage {geranium.totals()}')
    check(fuchsia.totals()==(1201,450),f'Unexpected Fuchsia coverage {fuchsia.totals()}')
    check(dianthus.totals()==(1182,442),f'Unexpected Dianthus coverage {dianthus.totals()}')
    check(periwinkle.totals()==(1166,439),f'Unexpected Periwinkle coverage {periwinkle.totals()}')
    check(delphinium.totals()==(1132,422),f'Unexpected Delphinium coverage {delphinium.totals()}')
    check(carnation.totals()==(1097,410),f'Unexpected Carnation coverage {carnation.totals()}')
    check(alyssum.totals()==(1073,404),f'Unexpected Alyssum coverage {alyssum.totals()}')
    check(calendula.totals()==(1033,386),f'Unexpected Calendula coverage {calendula.totals()}')
    check(flax.totals()==(1027,382),f'Unexpected Flax coverage {flax.totals()}')
    check(lavatera.totals()==(992,369),f'Unexpected Lavatera coverage {lavatera.totals()}')
    from . import prologue, training, fusion
    if history is not None:
        history.extend(chamomile.batches)
    oxalis=chamomile.extend((prologue.IDS,prologue.LINES))
    check(oxalis.totals()==(1422,554),'Oxalis event coverage')
    M=field_progress.Milestone
    meadowsweet=oxalis.extend((training.FIRST,training.SPANS))
    check(meadowsweet.totals()==(1430,556),'Training event coverage')
    starflower=meadowsweet.extend((fusion.LINES,[line for rows in fusion.LINES.values() for line in rows]))
    check(starflower.totals()==(1455,566),'Fusion event coverage')
    from . import residents, town_choices, voyages, recruits, fairies, captain, launch, anchors, shorts, moses, professor, minstrel, contracts, dragon, east, huang
    bellflower=starflower.extend((residents.LINES,residents.LINES.values()))
    check(bellflower.totals()==(1541,652),'Bellflower event coverage')
    catmint=bellflower.extend((town_choices.LINES,[line for rows in town_choices.LINES.values() for line in rows]))
    check(catmint.totals()==(1686,725),f'Catmint event coverage {catmint.totals()}')
    feverfew=catmint.extend((voyages.LINES,[line for rows in voyages.LINES.values() for line in rows]))
    check(feverfew.totals()==(1807,780),'Feverfew event coverage')
    lunaria=feverfew.extend((recruits.LINES,[line for rows in recruits.LINES.values() for line in rows]))
    check(lunaria.totals()==(1923,826),'Lunaria event coverage')
    vervain=lunaria.extend((fairies.LINES,[line for rows in fairies.LINES.values() for line in rows]))
    check(vervain.totals()==(2024,895),'Vervain event coverage')
    samphire=vervain.extend((captain.LINES,[line for rows in captain.LINES.values() for line in rows]))
    check(samphire.totals()==(2061,903),'Samphire event coverage')
    seafoam=samphire.extend((launch.LINES,[line for rows in launch.LINES.values() for line in rows]))
    check(seafoam.totals()==(2075,908),'Seafoam event coverage')
    seagrass=seafoam.extend((anchors.LINES,[line for rows in anchors.LINES.values() for line in rows]))
    check(seagrass.totals()==(2104,922),'Seagrass event coverage')
    begonia=seagrass.extend((shorts.LINES,[line for rows in shorts.LINES.values() for line in rows]))
    check(begonia.totals()==(2174,937),'Begonia event coverage')
    mullein=begonia.extend((moses.LINES,[line for rows in moses.LINES.values() for line in rows]))
    check(mullein.totals()==(2232,959),'Mullein event coverage')
    elder=mullein.extend((professor.LINES,[line for rows in professor.LINES.values() for line in rows]))
    check(elder.totals()==(2343,968),'Elder event coverage')
    harebell=elder.extend((minstrel.LINES,[line for rows in minstrel.LINES.values() for line in rows]))
    check(harebell.totals()==(2378,979),'Harebell event coverage')
    goldenrod=harebell.extend((contracts.LINES,[n for ids in contracts.LINES.values() for n in ids
                                                if n not in (73277,63309)]))
    check(goldenrod.totals()==(2409,993),'Goldenrod event coverage')
    jacaranda=goldenrod.extend((dragon.LINES,[n for ids in dragon.LINES.values() for n in ids]))
    check(jacaranda.totals()==(2430,996),'Jacaranda event coverage')
    peach=jacaranda.extend((east.LINES,[n for ids in east.LINES.values() for n in ids]))
    check(peach.totals()==(2478,1009),'Peach event coverage')
    bramble=peach.extend((huang.LINES,[n for ids in huang.LINES.values() for n in ids]))
    check(bramble.totals()==(2488,1016),'Bramble event coverage')
    milestones=[
        M('Azalea',current,'../azalea/paired/index.html',''),
        M('Iris',joined,'../iris-pilot/index.html','Yarmouth, government choices and both Evil Ogre panels.'),
        M('Lobelia',latest,'../lobelia/index.html','The weapon shop, government status and Mikhail’s commands.'),
        M('Primrose',primrose,'../primrose/index.html','29 Steam records cover Nora’s workshop, plus three Help entries in Loanne. The 15 restored battle positions are tracked separately. Other branches of a counted script can still be in Japanese.'),
        M('Rosehip',rosehip,'../rosehip/index.html','Pidona adds 25 distinct records and the government advisors add 11. One older Divine Order line already counted. The Yarmouth fight now shows five more English commands, including after canceling Defend.'),
        M('Redbud',redbud,'../redbud/index.html','Domestic and Diplomacy add 32 active records and Military adds 22. A disabled Steam award and four Yarmouth battle labels are tracked separately.'),
        M('Verbena',verbena,'../verbena/index.html','House Claudius adds eleven records and development adds six. The 41 item names and two Warbat attack titles count separately. Thomas’s recorded route reaches Pidona again.'),
        M('Sundew',sundew,'../sundew/index.html','Old Town adds 20 records around Muse’s house and 13 across the street conversations, Charl’s offer and the dream. The Lightspeed title counts separately.'),
        M('Jonquil',jonquil,'../jonquil/index.html','Loanne adds 19 crisis and tax messages plus two completion notices. The 43 product labels and Robin’s three spoken techniques count separately.'),
        M('Crocus',crocus,'../crocus/index.html','Thomas can stay with Muse. Two scripts add 15 distinct Steam records. The older English greeting and a pause without words are excluded.'),
        M('Heather',heather,'../heather/index.html','Rest, summon Shadow and hear his two reports. Fourteen records are new. The battle experiment remains separate.'),
        M('Aster',aster,'../aster/index.html','Sarah can invite Ellen or leave with her first companion. Both travel replies and the live name are covered. The preceding line about returning to Sinon remains Japanese.'),
        M('Petunia',petunia,'../petunia/index.html','Ellen mentions Sinon and calls Sarah back on a solo visit. Seven Yarmouth battle labels are translated.'),
        M('Anemone',anemone,'../anemone/index.html','Gon asks about Mitch. All eight replies, the palace warning and Charl’s thanks are covered. The rescue dialogue uses an assisted test actor.'),
        M('Nigella',nigella,'../nigella/index.html','Muse learns of Gon’s disappearance. Thomas rescues him in a full controller replay. The Loanne palace staff speak English.'),
        M('Lavatera',lavatera,'../lavatera/index.html','The town square and visitors to Muse gain English text. Sarah sees Wrapper and Acid in the forest and snow.'),
        M('Flax',flax,'../flax/index.html','Thomas meets Muse. Seven Pidona residents, the workshop request and the guest room also gain English.'),
        M('Calendula',calendula,'../calendula/index.html','Choose a job for the artisan. Charl, Aim, Kamaitachi and Firespit appear in English during the search for Gon.'),
        M('Alyssum',alyssum,'../alyssum/index.html','Fullbright makes an offer upstairs. Hear from Loanne and Yarmouth residents and choose what to ask the bartenders.'),
        M('Carnation',carnation,'../carnation/index.html','Sarah can join Thomas in Loanne. Ask about Pidona’s streets and hear Id Break and Aim on the way to Gon.'),
        M('Delphinium',delphinium,'../delphinium/index.html','Hear Khalid’s plans for Lance and Thomas’s invitation to Ellen. Visit the Pidona pub and both Yarmouth traders.'),
        M('Periwinkle',periwinkle,'../periwinkle/index.html','Return to Pidona from seven ports. Ask about five rumors and visit Monika in the palace.'),
        M('Dianthus',dianthus,'../dianthus/index.html','Julian and Monika walk through the forest. Speak to Muse and see five battle labels.'),
        M('Fuchsia',fuchsia,'../fuchsia/index.html','Walk the streets of Zweig and hear about Westos Forest. Monika asks to leave the palace.'),
        M('Geranium',geranium,'../geranium/index.html','Choose a song in the cave and open two chests in the dream.'),
        M('Violet',violet,'../violet/index.html','Rescue Monika, confront Godwin and learn the tournament rules.'),
        M('Daisy',daisy,'../daisy/index.html','Return to Loanne with the Minstrel and try the Silver Glove chest with full bags.'),
        M('Acacia',acacia,'../acacia/index.html','Follow the Rzhyev family in Ryblov, then negotiate live prices with the animal buyer in Zweig.'),
        M('Moss',moss,'../moss/index.html','Compare Julian and Monika alone in the dark or traveling with the Minstrel.'),
        M('Purslane',purslane,'../purslane/index.html','Hear both sides of the war in Faros and try Julian’s two sword commands.'),
        M('Tamarind',tamarind,'../tamarind/index.html','Follow the war into Stanley and listen at the pub.'),
        M('Hyssop',hyssop,'../hyssop/index.html','Sail with Monika, speak to Julian twice and discover the cargo.'),
        M('Gentian',gentian,'../gentian/index.html','Recruit four smiths for Pidona and try three choices in the business menu.'),
        M('Cardoon',cardoon,'../cardoon/index.html','Julian’s Broadsword is now in English. The battle labels count separately.'),
        M('Cassava',cassava,'../cassava/index.html','Visit Fullbright in Wilmington and compare both departures for Zweig.'),
        M('Cherimoya',cherimoya,'../cherimoya/index.html','Follow Julian and Monika to the reunion and try the company menu.'),
        M('Pomelo',pomelo,'../pomelo/index.html','Visit Vanguard by ferry or switch Julian to his unarmed commands.'),
        M('Chamomile',chamomile,'../chamomile/index.html','Compare both stair warnings and the two landings.'),
        M('Celandine',chamomile,'../celandine/index.html','Check Events, hold Y on a formation or open a full bag in Equipment.'),
        M('Cyclamen',chamomile,'../cyclamen/index.html','Check Leonid’s Skills and the Inventory and Warehouse figures.'),
        M('Cornflower',chamomile,'../cornflower/index.html','Search the 320 enemy slots and compare both battle panels.'),
        M('Buttercup',chamomile,'../buttercup/index.html','Search 576 battle move records or compare both sides of the action panel.'),
        M('Snapdragon',chamomile,'../snapdragon/index.html','Compare selectable commands and backing out of Defend or Flee.'),
        M('Nasturtium',chamomile,'../nasturtium/index.html','Compare spoken moves, item receipts and breakage messages.'),
        M('Honeysuckle',chamomile,'../honeysuckle/index.html','Compare level increases, skill mastery and ward messages.'),
        M('Gladiolus',chamomile,'../gladiolus/index.html','Compare encounters, defeat names and battle dialogue.'),
        M('Camellia',chamomile,'../camellia/index.html','Compare Commander Mode, its seven strategies, the Backpack and shortcut redraws.'),
        M('Gazania',chamomile,'../gazania/index.html','Compare the 27 named army formations and shared awards.'),
        M('Arnica',chamomile,'../arnica/index.html','Compare live captains and soldier counts on both sides.'),
        M('Cleome',chamomile,'../cleome/index.html','Compare 62 army notices and search all 87 lines.'),
        M('Cowslip',chamomile,'../cowslip/index.html','Search every fixed army message and open any of the 205 captures.'),
        M('Bergenia',chamomile,'../bergenia/index.html','Play the 16 timed reports and compare the live counter.'),
        M('Scilla',chamomile,'../scilla/index.html','Compare live orders, formations and the scrolling challenge.'),
        M('Myrtle',chamomile,'../myrtle/index.html','Check all six army awards and the custom name crash repair.'),
        M('Lantana',chamomile,'../lantana/index.html','Compare the castle gate, siege reports and three diversion times.'),
        M('Amaryllis',chamomile,'../amaryllis/index.html','Check live names in the forest, rendezvous and failed diversion reports.'),
        M('Lobularia',chamomile,'../lobularia/index.html','Compare both gate scenes and all eight army titles.'),
        M('Caladium',chamomile,'../caladium/index.html','See the two commander losses and the surprise strategy.'),
        M('Heliotrope',chamomile,'../heliotrope/index.html','Compare the final four army reports.'),
        M('Forsythia',chamomile,'../forsythia/index.html','Compare Battle Prep and its two lists.'),
        M('Polyanthus',chamomile,'../polyanthus/index.html','Compare the tournament results and review the Phase 3 inventory.'),
        M('Ageratum',chamomile,'../ageratum/index.html','Review the first business screens and all 203 company names.'),
        M('Impatiens',chamomile,'../impatiens/index.html','Compare monetary amounts, bids and funding responses.'),
        M('Calathea',chamomile,'../calathea/index.html','Search the 536 business entries and compare the information and funding screens.'),
        M('Asphodel',chamomile,'../asphodel/index.html','Compare the negotiation messages and search all 255 property names.'),
        M('Wisteria',chamomile,'../wisteria/index.html','Compare the purchase, learned skill, quarterly results and 20 news notices.'),
        M('Mimosa',chamomile,'../mimosa/index.html','Compare company setup, a takeover challenge and the full directory.'),
        M('Oxalis',oxalis,'../oxalis/index.html','The four new records are the automatic prologue. Leave the controller idle to see all four.'),
        M('Hollyhock',oxalis,'../hollyhock/index.html','Compare the 16 tournament teams, winner panels and the formation at the first fight.'),
        M('Edelweiss',oxalis,'../edelweiss/index.html','Use this or later builds for the eastern map. Compare 52 place names and the star selection check.'),
        M('Snowdrop',oxalis,'../snowdrop/index.html','Compare all 18 original staff cards and the final logo.'),
        M('Meadowsweet',meadowsweet,'../meadowsweet/index.html','Eight training records include the menu, four guide pages and three cards.'),
        M('Starflower',starflower,'../starflower/index.html','Anna’s two menus and spell lessons include all four formation diagrams.'),
        M('Bellflower',bellflower,'../bellflower/index.html','86 complete dialogue runs across 118 pages. The comparison shows 11 assisted cases including the actual quest flag changes.'),
        M('Catmint',catmint,'../catmint/index.html','67 choices and 78 other passages. Compare shared replies and conditional choices in 22 assisted scenes.'),
        M('Feverfew',feverfew,'../feverfew/index.html','Vanguard navigation, the Arctic Lake job and red coral. Compare 32 paired cases including the three depths.'),
        M('Lunaria',lunaria,'../lunaria/index.html','Companions and trials. Compare 39 paired cases including two palace prompts with edited names.'),
        M('Vervain',vervain,'../vervain/index.html','The six butterfly routes, Zelnam and Huang. The latter part of the gallery has final battle spoilers.'),
        M('Samphire',samphire,'../samphire/index.html','All eight protagonists negotiate with the captain and ask Harman about the dolphin. The 108 versions count as 37 distinct records.'),
        M('Seafoam',seafoam,'../seafoam/index.html','Vanguard at night, the bartender, placing the figurine and the failed launch. The earlier English question counts once.'),
        M('Seagrass',seagrass,'../seagrass/index.html','Vanguard launches. Compare both destination exchanges, all four Abyss Gate choices and the eight warnings.'),
        M('Begonia',begonia,'../begonia/index.html','Compare the bandit’s three offers, Yarmouth, the temple, the circus and the Everfrost Crystal. The Japanese third payout is preserved.'),
        M('Mullein',mullein,'../mullein/index.html','Compare the Moses offers, rewards, help for Vanguard and both replies after the dispute at Deadman’s Well.'),
        M('Elder',elder,'../elder/index.html','The Professor’s dance, pets, rat and machine, plus the eight Moses gate replies. The 111 new entries include 63 fragments in the performance.'),
        M('Harebell',harebell,'../harebell/index.html','The Minstrel’s old and new songs, the choice to hear Dora’s story and a list of relics. Compare 44 pairs including the invitation to join.'),
        M('Goldenrod',goldenrod,'../goldenrod/index.html','Compare both mercenary offers, defeat and victory, the dolphin clue, the storeroom and bank withdrawals.'),
        M('Jacaranda',jacaranda,'../jacaranda/index.html','Gwayne’s alliance, the return with greater skill and Sarah’s meeting with the Young Boy.'),
        M('Peach',peach,'../peach/index.html','Bai Meiniang, Zhi Ling, the Zelnam Tribe and Rashkuta. Three exchanges have separate versions for all eight protagonists.'),
        M('Bramble',bramble,'../bramble/index.html','The rooftop confrontation and the live party list at the eastern gate.')]
    updates=[]
    for build in project_progress.STORY_BUILDS:
        index=import_module('.'+build.module,__package__).LINES
        previous=milestones[-1].coverage
        current=previous.extend((index,[n for ids in index.values() for n in ids]))
        check(current.totals()==build.totals,build.name+' event coverage')
        milestones.append(M(build.name,current,'../'+build.name.lower()+'/index.html',build.summary))
        updates.append(f'{build.name} adds {len(current.records-previous.records)} records. {build.summary} ')
    if ledger is not None:
        latest = milestones[-1]
        ledger.update(build=latest.name,records=sorted(latest.coverage.records),
                      scripts=sorted(latest.coverage.scripts))
    groups=field_progress.group_candidates(field_progress.scan(),milestones[-1].coverage)
    remaining = {i:sorted(ids) for rows in groups.values() for i,ids in rows.items()}
    check(remaining=={0x48e:[50543,50562],0x48f:[50588]},'New nearby dialogue requires review')
    change=''.join(reversed(updates))+'Bramble adds ten records and English in seven more scripts. All five gate choices use live English names. Peach adds 48 records across 14 scripts, one of which already contained English. Jacaranda adds 21 records and English in three more scripts. Goldenrod adds 31 records in 14 scripts including the two contracts and bank transactions. Harebell adds 35 records and 11 scripts for the Minstrel. Elder adds 111 entries in 11 scripts, including two partly translated events. Mullein adds 58 entries across 22 scripts in Moses. Begonia adds 70 entries across 15 town scripts. Seagrass adds the successful launch and the four Abyss Gate entrances. Seafoam adds the discovery, stolen dolphin and first launch attempt. Samphire adds the captain’s offers, hidden entrance, control room and Harman. Vervain adds fairy hints, the eastern campaign and late party replies. Lunaria adds recruitment, trial instructions and the Abyss Gates account. Feverfew adds the hunt, treasure hints and submarine choices. Catmint adds town choices, shared replies and branching requests. Bellflower adds town conversations, two guarded gates and branch replies. Starflower adds Anna’s spell menus and diagrams. Meadowsweet adds the training guide and drills. Snowdrop adds the original 1995 staff roll. Edelweiss adds the English map labels and restores the eastern list boundary. Hollyhock adds the tournament bracket and formation. Oxalis adds all four automatic prologue panels. Mimosa adds company setup and defensive bidding. Wisteria covers the quarterly results, funding and property notices, partner list and news. Asphodel adds 68 negotiation patterns and 52 more properties. Calathea adds 253 business entries and a live question. Impatiens adds grouped business amounts and first funding responses. Ageratum includes the first English account and bidding screens. Polyanthus completes the battle inventory with both tournament results. Forsythia covers the Battle Prep menus and help. Heliotrope completes all 153 army messages. Caladium covers commander losses and the surprise strategy. Lobularia adds two castle scenes and the challenge with eight titles. Amaryllis covers the forest, rendezvous and failed diversion. Lantana adds the castle gate, siege and diversion reports. Myrtle adds the six strategy awards and fixes the custom-name matchup crash. Scilla adds five army messages with live orders and formation names. Bergenia completes the timed reports and scrolling messages. Cowslip completes the 103 fixed army messages. Cleome adds 62 army messages, including 12 SFC drafts. Arnica translates the captains and soldier counts in the matchup. Gazania extends army formations from two to all 27 named slots. Camellia translates Commander Mode. Gladiolus adds seven notices and 20 battle scripts. Honeysuckle extends growth and mastery notices. Nasturtium adds spoken techniques and both item notifications. Snapdragon covers the command list and cancellations. Buttercup covers battle move titles. Cornflower covers enemy targets and attackers. Cyclamen completes the Phase 2 menu inventory. Celandine and Cyclamen leave field scripts unchanged. Chamomile adds both solo warnings and the remaining landing dialogue. Pomelo adds the Vanguard residents, pub and unarmed battle commands. Cherimoya adds the reunion and live business names. Cassava adds Wilmington, the shared farewell and Julian’s cabin visit. Cardoon adds Broadsword after checking Thomas and Julian. Gentian adds four workshop recruits and three business choices. Hyssop adds Monika’s voyage and the conversation in the hold. Tamarind adds Stanley and its map discoveries. Purslane adds Faros and two sword commands. Moss adds the dark-room conversations and Monika’s changing initial. Acacia adds Ryblov, House Rzhyev and the animal buyer in Zweig. Daisy adds two audiences and completes the three dream chest rewards. Violet adds Monika’s rescue, Godwin’s replies and the Zweig guard’s explanation and refusal. Geranium adds the cave bard and two dream rewards in eight voices. Fuchsia adds Zweig residents and the pub, all door replies at Muse’s house and the palace and cave on Monika’s branch. Dianthus adds five forest and cave lines, eleven records for Muse and five combat labels. Periwinkle adds seven ferry routes, five shared rumors and five palace conversations. Delphinium adds six Loanne pub scripts, the Pidona bartender, the Maximus clue and four Yarmouth replies. Carnation adds Thomas’s conversation with Sarah, the Pidona junction and eight spoken attacks. Alyssum adds both pubs, Yarmouth residents and Fullbright’s first business proposal. Calendula adds both workshop assignments and their capacity redirects plus four battle labels. Flax adds 35 distinct records in Pidona, including the full story Thomas hears at Muse’s. Lavatera adds 13 scripts in Loanne and Pidona and the Wrapper and Acid battle positions. Nigella adds the search for Gon and eight Loanne palace staff scripts. Anemone adds Gon’s rescue dialogue and both palace exit messages. Petunia adds the Sinon lead-in, the solo reply and seven Yarmouth battle labels. Aster adds both answers at Ellen’s table. Heather adds the two palace bedroom doors and both of Shadow’s reports. Crocus adds the Dream Eater warning, the children’s conversation and the exchange when Muse wakes. Jonquil brings government warnings, workshop deliveries and Robin’s three spoken moves. Sundew adds the Dream Eater choice, street conversations and the Lightspeed title. Verbena restores Thomas’s kitchen timing and adds House Claudius, weapon and armor development, Poison Fangs and Ultrasonic Wave. Redbud adds price tiers, diplomatic choices, donations, military proposals and research awards, plus the Souffle, Robin and Warbat labels. Rosehip adds Cain’s follow-up, Nora’s options, the Divine Order, government invitations and five Yarmouth commands. Primrose adds the Pidona workshop and government Help, and keeps 15 command positions in English after Defend. Lobelia adds two Robin scenes, the government status panel and five commands for Mikhail. Iris combines Yarmouth dialogue, the government menus and both Evil Ogre panels. Azalea gained 90 records and English in 42 more scripts since Pepper. The later recordings cover three visits to Julian, Julian recruiting each of four companions, Ellen’s return to Khalid, both answers to Sarah at Thomas’s table and all three outcomes of the Princess Guard offer. Both acceptances now reach the guards, the kitchen staff and Julian’s visit to the throne. Battle checks also cover eleven attack awards, four growth notices, three enemy names, four more commands, Mikhail’s shorter list and two attack announcements on Katarina’s route. The Evil Ogre now names the last attacker in English in both recorded wins.'
    body=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Overall progress</title>
<style>{STYLE}
article{{overflow:auto}}table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}}
td,th{{padding:.5em;border-bottom:1px solid #38565b;text-align:right}}th:first-child{{text-align:left}}
summary{{cursor:pointer;padding:.55em 0;color:#93eac7}}
meter{{width:100%;accent-color:#93eac7}}tbody tr:last-child{{color:#ffdaa1}}
</style><main><small>ROMANCING SAGA 3 / PRIVATE TRANSLATION / 27 DECEMBER</small>
<h1>Translation progress</h1>
<aside><b>Phase 7A.2 · Japanese resource search</b>
<p><a href="../phase7a2/index.html">Open the search report</a> · <a href="../phase7a2/index.html#follow">Two leads for playtesting</a>. A forced diagnostic showed Japanese. No additional untranslated line was confirmed in ordinary play.</p>
<b>Phase 7A · Automated audit</b>
<p><a href="../phase7a/index.html">Inspect the translation audit</a> · <a href="../blackberry/ending/index.html">Ending and credits</a>. Blackberry remains the private playtest build. The 93% planning estimate includes earlier checks. Full playthroughs, editing and final hardware verification are still ahead.</p>
<p><a href="../../build/latest-build/RS3-English-Blackberry-ExHiROM.sfc">Private ROM</a> · <a href="../../build/latest-build/RS3-JP-v1.1-to-English-Blackberry-ExHiROM.ips">IPS for unheadered Japanese v1.1</a> · <a href="../blackberry/index.html">21 screenshot pairs</a></p></aside>
<p><a href="#estimate">About {project_progress.OVERALL:.0f}% complete</a> · {milestones[-1].name} · <a href="#pace">Speed since the workflow change</a> · <a href="#inventory">Original script inventory</a> · <a href="#overnight">Growth since Iris</a></p>
<nav><a href="{milestones[-1].gallery}">Latest comparison</a><a href="../jonquil/index.html#letters">Government</a><a href="../jonquil/index.html#checks">Outpost replay</a><a href="../carnation/4acd8f5f/battle/index.html">Carnation battle comparison</a><a href="../lotan/kitchen/index.html">Latest repair</a><a href="../lotus-meeting/final/index.html">Palace dialogue</a><a href="../azalea/paired/index.html">Last attacker</a><a href="paired/index.html">Cumin in pictures</a><a href="../story-map/cumin/index.html">Explore all scripts</a>
<a href="../chervil/progress.html">Chervil playtest</a><a href="../../docs/{milestones[-1].name.lower()}.md">Build notes</a></nav>
{project_progress.pivot(milestones)}
{field_progress.inventory_panel(milestones)}
{field_progress.dashboard(milestones,builds['cumin'][0])}
{project_progress.growth(milestones)}
<details open id="estimate"><summary>Overall effort estimate and remaining work</summary>
<p>We estimated <strong>44%</strong> (40–45%) at Cherimoya and <strong>50%</strong> at Cyclamen.
Closing tools and menus added six points, including work already present before the pivot.
The first six battle builds lifted our estimate for battles and army commands from 62% to 80%.
That closes about half of the previously outstanding work in this area and adds 1.8 points overall.
<a href="../camellia/index.html">Commander Mode</a> and <a href="../gazania/index.html">army formations</a>, plus the <a href="../arnica/index.html">matchup</a>, followed that review.
<a href="../heliotrope/index.html">Heliotrope</a> completes all 153 army messages with wording.
<a href="../forsythia/index.html">Forsythia</a> adds Battle Prep. We held the estimate at <strong>52%</strong> through that checkpoint.
<a href="../polyanthus/index.html">Polyanthus</a> closes the known battle inventory, bringing the weighted total to 53.8%.
The business builds, prologue, tournament bracket, destination labels, staff roll, army training and spell tutorials bring Phase 4 from 20% to an estimated 65%. The <a href="../phase4/index.html">combined review</a> closes the known Phase 4 inventory and brings the weighted total to 61.8%. The first story batch moves our planning estimate for that phase from 22% to 23%, bringing the total to 62.2%. Town choices and replies bring the story estimate to 25% and the weighted total to 63%. Feverfew moves the story estimate to 26% and overall effort to 63.4%. Lunaria brings story and quests to 27% and the weighted estimate to 63.8%. Vervain takes these estimates to 28% and 64.2%. Samphire takes them to 29% and 64.6%.</p>
{project_progress.overview(areas=project_progress.LATEST,spell_folder='../chervil/cage',changes='<details><summary>Build history</summary>'+change+'</details>')}</details>
{field_progress.queue_html(groups,dormant=True)}
<section>''']
    for path,title in [('julian/trial/walk/page0','Julian at the pub'),('home/trial/ordinary/t28590','The doorman in Pidona'),
                       ('army/trial/luna/new2','An award after victory'),('targets/trial/thomas/Helldiver','Choosing a target')]:
        body.append(pic(c.ROOT,c.ROOT/(path+'.png'),title))
    body.append('''</section><h2 id="story">How far do the openings go?</h2>
<aside>The Cumin audit found English in <b>96 of 158 scripts</b> reached during the eight opening recordings. The earlier Chervil trial had <b>91 of 154</b>. A script can have several branches or no dialogue at all. One English branch counts once even when other branches still need work.</aside>
<p>Each Steam record counts once, even when multiple characters share it. Only controller visits count toward the last column. Temporary party members, forced rewards and changed story flags stay outside the visit totals.</p>
<article><table><thead><tr><th>Build</th><th>Steam records</th><th>Scripts with English</th><th>Reached with English</th></tr></thead><tbody>''')
    for key,((n,s,seen,total),_)in builds.items():
        label={'chervil':' · playable','sorrel':' · emulator','cumin':' · emulator'}.get(key,'')
        body.append(f'<tr><th><a href="../story-map/{key}/index.html">{key.title()}</a>{label}</th><td>{n}</td><td>{s}</td><td>{seen} / {total}</td></tr>')
    body.append('''</tbody></table></article><details><summary>Compare the eight openings</summary>
<article><table><thead><tr><th>Character</th><th>Chervil</th><th>Cumin</th></tr></thead><tbody>''')
    for hero,(n,total) in builds['cumin'][1].items():
        a,b=builds['chervil'][1][hero]
        body.append(f'<tr><th>{hero.title()}</th><td>{a} / {b}</td><td>{n} / {total}</td></tr>')
    body.append('''</tbody></table></article><p>Khalid reaches three more scripts talking to Julian. Katarina skips a Japanese plural ending at Thomas’s house. Thomas passes through the same entrance without speaking to the doorman.</p></details>
<h2>What remains in these recordings?</h2>
<p>We inspected the <a href="../story-map/cumin/audit.json">62 scripts without tracked English</a>. Two contain lettering, 19 contain explicit script calls and 41 have neither. Some of those 41 still choose a branch, as the pub does before Julian speaks. The two are a pub grammar helper and the <a href="../../docs/army-sitrep.md">optional army report</a>. Its translation stays out while we investigate a change in soldier positions. Other branches, menus and graphics can still show Japanese.</p>
<h2>What passed in Cumin</h2>
<p>The <a href="paired/extended.json">extended tests</a> include 27 save reloads, 360 forest exits and all 42 spells. In Sunshine, 36 brightness writes moved within the same blank scanlines. All brightness values matched. See the <a href="../../docs/cumin.md">test notes</a> for the timing and Squall capture comparisons.</p>
<h2>Emulator checks since Cumin</h2>
<p><a href="../cumin-thomas/paired/index.html">Thomas’s farewell to Julian</a> has a separate emulator comparison with eight names and two reading speeds. <a href="../cumin-sisters/paired/index.html">Sarah and Ellen’s replies</a> passed 96 paired replays with 672 English windows. The <a href="../cumin-travel/final/index.html">two travel replies</a> add eight speaker versions in 114 paired tests. Together these studies cover eleven more Steam records in seven scripts. Before Carob, these studies brought the experimental total to 495 records across 172 scripts. The assisted visits stay outside Cumin’s totals.</p>
<h2>Three new controller routes</h2>
<p><a href="../cumin-walk/index.html">Compare all three visits</a> from power-on. The player types Luna and meets Julian as Thomas, Sarah and Ellen. All 27 English windows match the Bold font. Sarah has one extra advance for “I get it.” All three routes return control on the same frame as Cumin. These experimental recordings are separate from the eight-opening ledger above.</p>
<section>''')
    body.append(pic(c.ROOT,r.WORK/'cumin-walk/thomas/paired/trial/t116566.png','Thomas · controller replay'))
    body.append(pic(c.ROOT,r.WORK/'cumin-walk/sarah/paired/trial/t198028.png','Sarah · controller replay'))
    body.append('</section><section>')
    body.append(pic(c.ROOT,r.WORK/'cumin-walk/ellen/paired/trial/t225784.png','Ellen · controller replay'))
    body.append(pic(c.ROOT,root/'spells/none/speech.png','In battle · Sunshine'))
    body.append('''</section><h2>Caraway · Four battle commands</h2>
<p><a href="../caraway-commands/joined/index.html">See all four commands and the B button checks</a>. Both builds followed the same inputs through 541,143 frames across the three pub visits. The new labels use the approved Bold font. The story total stays at 495 because these four labels are menu entries.</p><section>''')
    for side,caption in [('control','Before · Sarah at the river'),('trial','After · Longbow and Id Break')]:
        body.append(pic(c.ROOT,commands.root/'sarah'/side/'t105841.png',caption))
    body.append('''</section><h2>Caper · Fifth-row shortcuts</h2>
<p><a href="../caper/verified/index.html">Compare both command trials</a>. Defend and Flee now render in English on row five in a separate emulator build. The three full recordings match Caraway. The wider six-command trial passed 29 local screenshot pairs but changes later gameplay on the longer recordings. It remains on hold.</p>
<h2>Chive · Thomas’s bow at the pass</h2>
<p><a href="../chive/paired/index.html">Rapid Volley and Id Break</a> now work together in the last two rows of the existing wide menu. All three power-on replays matched the earlier gameplay records. We also checked the letters in all 20 appearances and both shortcuts on both rows. These two positions leave the story count unchanged.</p><section>''')
    for side,title in [('control','Before · two Japanese commands'),('trial','Chive · four English commands')]:
        body.append(pic(c.ROOT,bow.root/'ellen'/side/f't{bow.play.BOW}.png',title))
    body.append('''</section><h2>Mint · Two bow skill orders</h2>
<p><a href="../mint/final/index.html">All 112 menu appearances</a> now show Rapid Volley and, when learned, Shadow Weave in their original order on the five-cell panels. All three routes agree through Julian’s pub. Ten cancellations restored the correct English row. The shortest four-cell panels remain under review.</p><section>''')
    for h,n,title in [('sarah',23691,'Thomas · Rapid Volley first'),('ellen',20453,'Thomas · Shadow Weave first')]:
        body.append(pic(c.ROOT,mint.root/h/'trial'/f't{n}.png',title))
    body.append('''</section><h2>Carob · Julian visits Sarah</h2>
<p><a href="../carob/paired/index.html">Compare nine names and both choices</a>. The trial reaches 500 records across 174 scripts with five new Steam entries. All 120 assisted comparisons agreed on party state and return to play. The opening ledger stays at 96 of 158.</p><section>''')
    for n,title in [(0,'Sarah asks Julian about his plans'),(2,'Invite Sarah or say goodbye')]:
        body.append(pic(c.ROOT,pub.ROOT/'trial/482/493/JulianA/150/0'/f'page{n}.png',title))
    body.append('''</section><h2>Pepper · Julian visits Ellen</h2>
<p><a href="../pepper/paired/index.html">Compare both answers and the invitation</a>. Eleven more entries brought Pepper to 511 records across 177 scripts. All 72 pairs preserved the button sequence, party data and return to play. Eighteen earlier Sarah visits matched Carob.</p><section>''')
    for path,title in [('00/page4','Julian explains his decision'),('10/page6','Ellen replies to JulianA')]:
        body.append(pic(c.ROOT,ellen.ROOT/'trial/493'/('stock' if path.startswith('00')else 'JulianA')/'150'/(path+'.png'),title))
    body.append('''</section><h2>Julian returns to Loanne</h2>
<p><a href="../pepper-walk/paired/index.html">Follow Julian from power-on</a>. Both recruitments are now verified with regular controller inputs. The tests checked all 23 dialogue windows and 274,682 frames per build. <a href="../pepper-walk/orders/index.html">Two more recordings</a> confirm how Julian’s answer changes with his first recruit.</p><section>''')
    for hero,n,title in [('sarah',136175,'Sarah · lower window'),('ellen',136647,'Ellen · Julian’s two answers')]:
        body.append(pic(c.ROOT,julian.root/hero/'trial'/f't{n}.png',title))
    body.append('''</section><h2>Sumac · Thomas and Khalid</h2>
<p><a href="../sumac/final/index.html">Both invitations, ship directions and farewells</a> bring the trial to 526 records across 183 scripts. Two full controller routes matched Pepper on party data and return to play over 276,602 frames per build. The 73 assisted pairs include Ellen’s separate route to the ship directions.</p><section>''')
    for path,title in [('thomas/t136415','Thomas · set out for Pidona'),('khalid/t136548','Khalid · ship to Zweig')]:
        body.append(pic(c.ROOT,sumac.ROOT/(path+'.png'),title))
    body.append('''</section><h2>Lovage · Ellen returns to Khalid</h2>
<p><a href="../lovage/paired/index.html">See the greeting and the invitation</a>. Lovage reached 533 records across 185 scripts. Two extra presses keep the English lines readable. Gameplay matches over 234,527 frames per build, including the four frames when Ellen steps away.</p><section>''')
    for tick,title in [(232296,'Khalid · back at the table'),(233396,'Ellen · both windows in English')]:
        body.append(pic(c.ROOT,lovage.ROOT/'trial'/f't{tick}.png',title))
    body.append('''</section><h2>Savory · Ellen’s decision</h2>
<p><a href="../savory-loanne/paired/index.html">Follow both choices at Thomas’s table</a> or <a href="../savory-loanne/paired/index.html#words">step through Ellen’s five pauses</a>. The trial has 553 records across 188 scripts. Both controller recordings matched the earlier outcomes over 464,143 frames per build. The 18 checkpoint pairs also checked eight different names and the conversation after Sarah has left.</p><section>''')
    for mode,n,title in [('allow',228376,'Sarah asks to come along'),('refuse',230786,'Ellen apologizes to Thomas')]:
        body.append(pic(c.ROOT,savory.ROOT/'trial'/mode/f't{n}.png',title))
    body.append('''</section><h2>Chicory · The Princess Guard</h2>
<p><a href="../chicory-palace/paired/index.html">See Mikhail’s invitation</a> or <a href="../chicory-palace/paired/index.html#choices">compare the three outcomes</a>. The trial has 566 records across 197 scripts. All three power-on routes returned control on the original frames. Another 16 checkpoint pairs covered custom names, the other two palace branches and the treasury increase.</p><section>''')
    for n,title in [(134120,'Mikhail invites Julian'),(134880,'Monika asks Julian to reconsider')]:
        body.append(pic(c.ROOT,chicory.ROOT/'trial/no'/f't{n}.png',title))
    body.append('''</section><h2>Borage · Inside the palace</h2>
<p><a href="../borage-guards/paired/index.html">Follow both guards</a> or <a href="../borage-guards/paired/index.html#names">compare custom names</a>. The trial has 568 records across 199 scripts. Four visits from power-on covered the guards after both acceptances. All 13 additional name comparisons preserved the original outcomes.</p><section>''')
    for row,title in zip(guards['cold'][:2],['Keep Monika safe','A skeptical guard']):
        body.append(pic(c.ROOT,borage.ROOT/'trial/yes'/row['guard']/f"t{row['shot']}.png",title))
    body.append('''</section><h2>Cress · The palace kitchen</h2>
<p><a href="../cress-kitchen/balanced/index.html">Join Julian in the kitchen</a> or <a href="../cress-kitchen/balanced/index.html#names">compare all eight names</a>. The trial has 570 records across 201 scripts. Both power-on visits and 64 checkpoint pairs passed. The new leader lookup also preserved 29 earlier recordings.</p><section>''')
    for tick,title in [(136382,'A complaint about picky eaters'),(136845,'A little extra for Julian')]:
        body.append(pic(c.ROOT,cress.ROOT/f'trial/yes/t{tick}.png',title))
    body.append('''</section><h2>Salsify · Trying the throne</h2>
<p><a href="../salsify-throne/paired/index.html">Follow Julian to the throne</a> or <a href="../salsify-throne/paired/index.html#voices">compare all four Steam replies</a>. The trial has 572 records across 202 scripts. Both power-on visits preserved the movement and the seated pause. The eight speaker checks use a checkpoint.</p><section>''')
    for tick,title in [(136370,'Julian inspects the throne'),(136625,'Julian takes a seat')]:
        body.append(pic(c.ROOT,salsify.ROOT/f'trial/yes/t{tick}.png',title))
    body.append('''</section><h2>Mallow · Three more visits to the throne</h2>
<p><a href="../mallow-throne/final/index.html">Compare Katarina’s reaction, Monika’s prayer and Mikhail’s choices</a>. The trial has 576 records across 205 scripts. All 13 visits use a checkpoint with changed story flags. The government menu after choosing work still needs translation.</p><section>''')
    for path,title in [('prayer/183/stock/t136862.png','Monika’s prayer'),('rest/183/stock/t136496.png','Taking a break')]:
        body.append(pic(c.ROOT,mallow.ROOT/'trial'/path,title))
    body.append('''</section><h2>Clover · Katarina explores Loanne</h2>
<p><a href="../clover-palace/paired/index.html">See Katarina at the throne</a> and <a href="../clover-palace/paired/index.html#guards">compare three guards</a>. The trial has 580 records across 209 scripts. Four power-on routes confirm two locked doors, three appearances of the same greeting and Katarina’s earlier throne line. The two additional guard shouts use a checkpoint.</p><section>''')
    for path,title in [('throne/t10366.png','Katarina at the throne'),('table/t10352.png','A guard at the table')]:
        body.append(pic(c.ROOT,clover.ROOT/'trial'/path,title))
    body.append('''</section><h2>Poppy · Hiding Katarina’s equipment</h2>
<p><a href="../poppy-gear/final/index.html">Follow Katarina’s search</a> or <a href="../poppy-gear/final/index.html#decision">compare both menus</a>. The trial has 589 records across 214 scripts. Six power-on walks cover all nine new entries. Gear, storage flags and movement match across 26 visits and 36 single-frame button checks.</p><section>''')
    for path,title in [('retrieve/t10770.png','Hiding the gear'),('leave/t11010.png','Leaving it in storage')]:
        body.append(pic(c.ROOT,poppy.ROOT/'trial'/path,title))
    body.append('''</section><h2>Iris · Mikhail names the five heroes</h2>
<p><a href="../iris-rescue/final/index.html">Compare the speech after Katarina’s rescue</a>. All five names now match the English on Khalid’s route. Three walks from power-on and nine assisted edits cover the repair. The Steam count stays the same.</p><section>''')
    for side,title in [('control','Before the repair'),('trial','After the repair')]:
        body.append(pic(c.ROOT,iris.ROOT/side/'ordinary/t12245.png',title))
    body.append('''</section><h2>Lilac · The dungeon key</h2>
<p><a href="../lilac-key/final/index.html">Compare the four new lines</a> and follow Katarina through her arrest. She can hide the key, escape the cell and meet Mikhail upstairs. The trial reaches 593 records across 218 scripts. Four power-on routes cover both outcomes.</p><section>''')
    for path,title in [('t10799','Picking up the key'),('t12111','Hiding it in the cell')]:
        body.append(pic(c.ROOT,lilac.ROOT/'trial/hide'/(path+'.png'),title))
    body.append('''</section><h2>Lotus · Outside the throne room</h2>
<p><a href="../lotus-meeting/final/index.html">Follow Katarina through the reunion and victory</a>. The trial reaches 601 records across 219 scripts. Default and typed Katarina match. Both versions win the throne fight on the same frame. Two commands on Mikhail’s panel still show Japanese here.</p><section>''')
    for path,title in [('t18860','Mikhail greets Katarina'),('t19760','Baron Godwin')]:
        body.append(pic(c.ROOT,lotus.ROOT/'trial/normal'/(path+'.png'),title))
    body.append('''</section><h2>Peony · Mikhail’s battle commands</h2>
<p><a href="../peony/final/index.html">Compare both command lists</a>. Estoc and Snake Shot now appear in English when Mikhail acts third. Six paired recordings cover 16 appearances of the menu.</p><section>''')
    for folder,title in [(lotus.ROOT/'victory/trial','Before · Lotus'),(peony.ROOT/'victory','After · Peony')]:
        body.append(pic(c.ROOT,folder/'t22416.png',title))
    body.append('''</section><h2>Orchid · Snake Shot and Artful Slash</h2>
<p><a href="../orchid/final/index.html">Compare the two attack announcements</a>. Mikhail and Khalid now call out their techniques in English. Only their lettering changed across 8,449 battle frames.</p><section>''')
    for side,title in [('control','Before · Peony'),('trial','After · Orchid')]:
        body.append(pic(c.ROOT,orchid.ROOT/side/'t22624.png',title))
    body.append('''</section><h2>Azalea · The Evil Ogre’s last words</h2>
<p><a href="../azalea/paired/index.html">Compare both victories</a> and <a href="../azalea/paired/index.html#names">see the name tests</a>. The last attacker’s name and the Steam line appear in the same 138 frames in each recorded victory. The battle message is tracked separately from field dialogue.</p><section>''')
    for side,title in [('control','Before · Orchid'),('trial','After · Azalea')]:
        body.append(pic(c.ROOT,azalea.ROOT/'route'/side/'t29715.png',title))
    body.append('''</section><p>The <a href="../chervil-scene/windows.html">Loanne conversation</a> and <a href="../coriander-battle/layout.html">growth message</a> layouts are approved. Fatima’s manual pages and later quest routes still need integration.</p>
<nav><a href="../chervil-hardware/RS3-Chervil-ExHiROM.sfc">Earlier Chervil · 8 MiB</a><a href="../../docs/preview-juniper-events.md">Standard 4 MiB ROM and IPS</a></nav></main></html>''')
    page=''.join(body)
    for url in re.findall(r'(?:src|href)="([^"]+)"',page):
        check((f'id="{url[1:]}"' in page if url.startswith('#') else (c.ROOT/url.partition('#')[0]).is_file()),'Broken report link '+url)
    return page


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report-only',action='store_true',help='Use the existing opening audit')
    if not parser.parse_args().report_only:
        tracker()
    ledger = {}
    (c.ROOT/'progress.html').write_text(render(ledger=ledger))
    (c.ROOT/'coverage.json').write_text(json.dumps(ledger)+'\n')
