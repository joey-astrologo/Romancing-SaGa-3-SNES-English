"""Join isolated Steam patches in memory, rejecting collisions, including stale guards."""
import struct
from . import camp_council, camp_julian, camp_literal, camp_supplies, juniper_checks
from . import pilot_steam, regression as r, rowan_expansion, selector
from .remaster import check


def overlay(cart,base,edited,ranges):
    """Require every patch byte to belong to its claimed range, including padding."""
    check(len(cart)==len(base)==len(edited)==0x800000,"Expected expanded images")
    cursor=0
    for lo,hi in sorted((*ranges,(0xffdc,0xffe0),(0x40ffdc,0x40ffe0))):
        check(cursor<=lo<hi<=len(base) and edited[cursor:lo]==base[cursor:lo],"Unexpected trial changes")
        if lo not in (0xffdc,0x40ffdc):
            check(cart[lo:hi]==base[lo:hi],f"Collision at {lo:06X}")
            cart[lo:hi]=edited[lo:hi]
        cursor=hi
    check(edited[cursor:]==base[cursor:],"Unexpected trailing changes")


def build(parent,*,tavern=False,align=False):
    council=juniper_checks.english(parent,mp=True)[0]
    julian=camp_julian.build(camp_literal.build(council))
    stock=camp_council.build(julian)
    info=camp_council.compile_event(julian)
    slot=0x410000+5*0x852
    cart=bytearray(camp_supplies.build(julian,parent[5]))
    overlay(cart,julian,stock,[(slot,slot+5),(0x414000,0x414600),(0x420000,0x423000),
                               (0x45024E,0x450254),(0x453000,0x453800+len(info["masks"]))])
    if tavern or align:
        base=rowan_expansion.relocate(parent)[0]
        if tavern:
            patched=pilot_steam.insert(base,pilot_steam.plan(True))
            table=pilot_steam.ENTRY
            pc=pilot_steam.FALLBACK
            overlay(cart,base,patched,[(table,table+5),(pc,pc+4),(0x425000,0x426000)])
        if align:
            aligned=rowan_expansion.relocate(parent,align_miss=True)[0]
            overlay(cart,base,aligned,[(selector.CODE,selector.CODE+56)])
    total=sum(cart)&65535
    for address in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",cart,address,total^65535,total)
    check(sum(cart)&65535==total,"Merged checksum drift")
    return bytes(cart)



# Reviewed bank 42 ranges for the combined image. The end is exclusive.
SLOTS={0x84A:(0x5000,0x5537),0x852:(0,0x0D9A),0x853:(0x3000,0x34D0),
       0x854:(0x4C00,0x4E10),0x855:(0x4900,0x49DE),0x856:(0x49DE,0x4B51),
       0x857:(0x4B51,0x4BC5),0x858:(0x4000,0x4850)}


def capture_routing(root,parent):
    image=build(parent,tavern=True,align=True)
    folder=root.resolve()/r.sha(image)[:8]/"routing"
    probe(folder,parent,image)


def probe(folder,parent,image):
    folder.mkdir(parents=True)
    juniper_checks.directory_trial.sweep(folder,image,parent[4],direct=True)
    juniper_checks.mc.marker_probe(folder/"markers",image,None,expanded=True)
    (folder/"markers/sha256.txt").write_text(r.sha(image))
    rowan_expansion.exp.base.marker_probe(folder/"markers43",image)
    rowan_expansion.exp.marker_probe(folder/"markers44",image,overflow=True)


def verify_routing(folder,parent,image,*,elm=None,arrival=None,orders=None,radom=False,loanne=False,larch=False,caldawing=False,throne=False,audience=False):
    """Compare captured destinations and glyph choices to the source compilers."""
    from . import sfc
    cumin_route=audience=='cumin'
    sorrel_route=cumin_route or audience=='sorrel'
    chervil_route=sorrel_route or audience=='chervil'
    coriander_route=chervil_route or audience=='coriander'
    tarragon_route=coriander_route or audience=='tarragon'
    rosemary_route=tarragon_route or audience=='rosemary'
    parsley_route=rosemary_route or audience=='parsley'
    oregano_route=parsley_route or audience=='oregano'
    marjoram_route=oregano_route or audience=='marjoram'
    fennel_route=marjoram_route or audience=='fennel'
    dill_route=fennel_route or audience=='dill'
    sage_route=dill_route or audience=='sage'
    thyme_route=sage_route or audience=='thyme'
    basil_route=thyme_route or audience=='basil'
    saffron_route=basil_route or audience=='saffron'
    anise_route=saffron_route or audience=='anise'
    clove_route=anise_route or audience=='clove'
    nutmeg_route=clove_route or audience=='nutmeg'
    cinnamon_route=nutmeg_route or audience=='cinnamon'
    sequoia_route=cinnamon_route or audience=='sequoia'
    redwood_route=sequoia_route or audience=='redwood'
    myules_route=redwood_route or audience=='myules'
    if myules_route:
        audience='gate'
    digest=r.sha(image)
    for name in ("selector","markers","markers43","markers44"):
        check((folder/name/"sha256.txt").read_text().strip()==digest,"Mixed routing images")
    english,spans,moving,bits,_=juniper_checks.english(parent,mp=True)
    address=rowan_expansion.exp.address
    slots={n:(a+0xc00000,b+0xc00000) for n,_,a,b in sfc.event_ranges(parent[0])}
    for n,a,b in parent[4]:
        first=address(a+0xc00000) if n in spans else a+0xc00000
        slots[n]=(first,first+b-a)
    for n,(a,b) in SLOTS.items():
        slots[n]=(0x420000+a,0x420000+b)
    if elm is not None:
        # The four restored passages occupy the original FC span. 859
        # and 85A use two formerly empty regions of the new bank.
        from . import camp_elm,juniper_tavern
        slots[0x84A]=(juniper_tavern.START,juniper_tavern.START+len(juniper_tavern.plan().data))
        check(set(elm)==set(camp_elm.EVENTS),"Missing camp replacement")
        for key,info in elm.items():
            slots[key]=(camp_elm.EVENTS[key][2],info["end"])
    if arrival is not None:
        check(elm is not None and set(arrival["events"])=={0x84c,0x84d},"Incomplete arrival")
        slots.update(arrival["events"])
    if orders is not None:
        from . import army_orders
        check(arrival is not None and set(orders)==set(army_orders.TARGETS),"Missing army orders")
        bits53=set(arrival["bits"])
        for key,record in orders.items():
            start=army_orders.TARGETS[key][2]
            end=start+len(record["data"])
            marks=record["markers"]
            check(bits53.isdisjoint(marks) and all(start<=m<end for m in marks),"Invalid order markers")
            bits53.update(marks)
            slots[key]=(start,end)
        arrival=dict(arrival,bits=bits53)
    if radom:
        from . import army_radom
        check(orders is not None,"Radom requires army orders")
        marks=army_radom.compile_event()["bits"]
        check(arrival["bits"].isdisjoint(marks) and all(0x532800<=m<0x533000 for m in marks),
              "Invalid post-battle markers")
        arrival=dict(arrival,bits=arrival["bits"]|marks)
    if loanne:
        from . import army_next
        check(radom,"Loanne needs the earlier camp conversation")
        marks=army_next.compile_events()["bits"]
        check(arrival["bits"].isdisjoint(marks) and all(0x533400<=m<0x533480 for m in marks),
              "Invalid Loanne markers")
        arrival=dict(arrival,bits=arrival["bits"]|marks)
    if larch:
        from . import yew_rumors, yew_loanne
        check(loanne,"Palace requires Loanne")
        _,events,marks=yew_rumors.compile_events(yew_rumors.ROM.read_bytes())
        palace=yew_loanne.compile_event()
        events[0x860]=(yew_loanne.START, palace["limit"])
        check(set(events)=={0x84f,0x850,0x860} and marks.isdisjoint(palace["bits"]),
              "Wrong forest and palace events")
        marks.update(palace["bits"])
        check(arrival["bits"].isdisjoint(marks) and all(
              any(lo<=m<hi for lo,hi in events.values()) for m in marks),"Invalid Larch markers")
        slots.update(events)
        arrival=dict(arrival,bits=arrival["bits"]|marks)
    if caldawing:
        from . import yew_caldawing
        check(larch,"Caldawing requires the shared forest clause")
        detail=yew_caldawing.compile_events()
        marks=set(detail["bits"])
        check(arrival["bits"].isdisjoint(marks) and len(marks)==52 and all(
              yew_caldawing.START<=m<detail["limit"] or 0x535471<=m<0x535494 for m in marks),
              "Invalid Caldawing markers")
        slots[0x851]=(yew_caldawing.START,detail["limit"])
        arrival=dict(arrival,bits=arrival["bits"]|marks)
    if throne:
        from . import larch_palace
        check(caldawing,"Throne requires the revised palace route")
        info=larch_palace.compile_event()
        marks=set(info["bits"])
        check(len(marks)==163 and marks.isdisjoint(arrival["bits"]) and
              all(larch_palace.START<=m<info["limit"] for m in marks),"Invalid throne markers")
        slots[0x861]=(larch_palace.START,info["limit"])
        arrival=dict(arrival,bits=arrival["bits"]|marks)
    if audience:
        from . import throne_follow
        check(throne,"The royal audience requires the throne sequence")
        if audience in ('katarina','farewell','exile','promise','resolve','gate'):
            from . import throne_katarina
            info=throne_katarina.compile_event(throne_katarina.SOURCE.read_bytes())
            expected=265
        elif audience=='julian':
            from . import throne_julian
            info=throne_julian.compile_event(throne_julian.SOURCE.read_bytes())
            expected=167
        else:
            check(audience is True,"Unknown royal audience revision")
            info=throne_follow.compile_event(throne_follow.SOURCE.read_bytes())
            expected=128
        start=throne_follow.t.START
        slots[0xb59]=(start,info["limit"])
        audience_marks=set(info["bits"])
        check(len(audience_marks)==expected and all(start<=m<info["limit"] for m in audience_marks),
              "Invalid audience markers")
        if audience in ('farewell','exile','promise','resolve','gate'):
            from . import throne_farewell as fare
            chapters=fare.compile_event(fare.SOURCE.read_bytes())
            addresses=chapters["events"]
            check(set(addresses)=={0xb69,0xb6a} and slots[0xb69]==(0xfcd683,0xfcd6dd)
                  and slots[0xb6a]==(0xfcd6dd,0xfcd6e7),
                  "Unexpected farewell event")
            additions=set(chapters["bits"])-audience_marks
            check(len(additions)==53 and len(chapters["bits"])==318 and
                  all(any(a<=pc<b for a,b in addresses.values()) for pc in additions),
                  "Invalid farewell markers")
            audience_marks.update(additions)
            slots.update(addresses)
            if audience in ('exile','promise','resolve','gate'):
                from . import throne_exile as exile
                hair=exile.h.compile_event(exile.h.SOURCE.read_bytes())
                answer=exile.c.compile_event(exile.c.SOURCE.read_bytes())
                ruling=exile.compile_event(exile.SOURCE.read_bytes())
                stories=dict(hair['events'])
                check(set(stories)=={0xb62,0xb66},'Missing B62 or B66')
                stories[0xb63]=(exile.c.START,answer['limit'])
                slots.update(stories)
                slots[0xb6b]=(exile.START,ruling['limit'])
                extra55=set(answer['bits'])-audience_marks
                extra53=set(ruling['bits'])-arrival['bits']
                check(len(extra55)==73 and len(answer['bits'])==391 and
                      all(any(lo<=pc<hi for lo,hi in stories.values())for pc in extra55),
                      'Bad hair or confession dispatch')
                check(len(extra53)==60 and len(ruling['bits'])==1722 and
                      all(exile.START<=pc<ruling['limit']for pc in extra53),'Bad exile dispatch')
                audience_marks.update(extra55)
                arrival=dict(arrival,bits=arrival['bits']|extra53)
                if audience in ('promise','resolve','gate'):
                    from . import throne_promise as promise
                    last=promise.compile_event(promise.SOURCE.read_bytes())
                    tail=set(last['bits'])-arrival['bits']
                    check(set(last['events'])=={0xb67,0xb64} and len(tail)==30
                          and len(last['bits'])==1752 and all(any(a<=pc<b for a,b in last['events'].values())
                          for pc in tail),'Unexpected promise event')
                    slots.update(last['events'])
                    arrival=dict(arrival,bits=arrival['bits']|tail)
                    if audience in ('resolve','gate'):
                        from . import throne_resolve as q
                        chapter=q.compile_event(q.SOURCE.read_bytes())
                        more=set(chapter['bits'])-arrival['bits']
                        check(set(chapter['events'])=={0xb65,0xb6c,0xb6d} and
                              all(slots[n]==(lo+0xc00000,hi+0xc00000) for n,(lo,hi) in q.NATIVE.items())
                              and len(more)==71 and len(chapter['bits'])==1823
                              and all(any(a<=pc<b for a,b in chapter['events'].values())for pc in more),
                              'Unexpected resolution event')
                        slots.update(chapter['events'])
                        arrival=dict(arrival,bits=arrival['bits']|more)
                        if audience=='gate':
                            from . import loanne_gate as gate
                            refusal=gate.compile_event(gate.SOURCE.read_bytes())
                            additional=set(refusal['bits'])-arrival['bits']
                            lo,hi=refusal['events'][0x496]
                            check(slots[0x496]==(0xfb3474,0xfb34a9) and len(additional)==9
                                  and len(refusal['bits'])==1832 and all(lo<=pc<hi for pc in additional),
                                  'Unexpected gate refusal')
                            slots[0x496]=(lo,hi)
                            arrival=dict(arrival,bits=arrival['bits']|additional)
    if myules_route:
        from . import myules
        if clove_route:
            from . import clove
            from . import anise
            if dill_route:
                from . import dill,fennel,marjoram,oregano,parsley,rosemary,tarragon,coriander,chervil,sorrel,cumin
                current=cumin if cumin_route else sorrel if sorrel_route else chervil if chervil_route else coriander if coriander_route else tarragon if tarragon_route else rosemary if rosemary_route else parsley if parsley_route else oregano if oregano_route else marjoram if marjoram_route else fennel if fennel_route else dill
                if oregano_route:
                    check(slots[0x40d]==(0x426f82,0x4271b3),'Unexpected earlier confrontation')
                if fennel_route:
                    check(slots[0x842]==(0xfc0ea1,0xfc1149),'Unexpected bedroom slot')
                check(digest==current.SHA and slots[0x4dd]==(0x427796,0x427912) and
                      slots[0x840]==(0x447046,0x44729a),'Wrong Dill parent')
                town=current.scenes(myules.first.SOURCE.read_bytes())
                check(town['events'][0x4dd]==(0x538700,0x5389a5),'Wrong bedroom override')
            elif sage_route:
                from . import sage
                check(digest==sage.SHA and slots[0x4dd]==(0x427796,0x427912),'Unknown Sage parent')
                town=sage.scenes(myules.first.SOURCE.read_bytes())
                check(town['events'][0x4dd]==(0x538700,0x5389a5),'Wrong bedroom override')
            elif thyme_route:
                from . import thyme
                check(digest in (thyme.SHA,thyme.TUNED),'Unknown Thyme build')
                town=thyme.scenes(myules.first.SOURCE.read_bytes())
            elif basil_route:
                from . import basil
                check(digest==basil.SHA,'Unknown Basil build')
                town=basil.scenes(myules.first.SOURCE.read_bytes())
            elif saffron_route:
                from . import saffron_trial
                layout=next((k for k,sha in saffron_trial.DIGESTS.items() if sha==digest),None)
                check(layout is not None,'Unknown Saffron layout')
                town=saffron_trial.scenes(myules.first.SOURCE.read_bytes(),layout)
            else:
                town=(anise if anise_route else clove).scenes(myules.first.SOURCE.read_bytes())
            check(slots[0x531]==(0x447698,0x44786f) and town['events'][0x531]==(0x534cc0,0x534fe2),
                  'Unexpected prior door slot')
        elif nutmeg_route:
            from . import nutmeg
            town=nutmeg.scenes(myules.first.SOURCE.read_bytes())
        elif cinnamon_route:
            from . import cinnamon_suite
            town=cinnamon_suite.scenes(myules.first.SOURCE.read_bytes())
        elif sequoia_route:
            from . import sequoia
            town=sequoia.scenes(myules.first.SOURCE.read_bytes())
        elif redwood_route:
            from . import redwood
            town=redwood.scenes(myules.first.SOURCE.read_bytes())
        else:
            town=myules.scenes(myules.first.SOURCE.read_bytes())
        check(set(town['bits'])==arrival['bits']|set(town['marks']) and
              arrival['bits'].isdisjoint(town['marks']) and len(town['bits'])==(6064 if cumin_route else 5975 if sorrel_route else 5781 if chervil_route else 5674 if coriander_route else 5558 if tarragon_route else 5485 if rosemary_route else 5437 if parsley_route else 5235 if oregano_route else 4916 if marjoram_route else 4823 if fennel_route else 4495 if dill_route else 4055 if sage_route else 3955 if thyme_route else 3766 if basil_route else 3475 if saffron_route else 3056 if anise_route else 2901 if clove_route else 2765 if nutmeg_route else 2577 if cinnamon_route else 2540 if sequoia_route else 2438 if redwood_route else 2023) and
              all(slots[n]==(lo+0xc00000,hi+0xc00000) for n,_,lo,hi in sfc.event_ranges(parent[0])
                  if n in town['events'] and not (clove_route and n==0x531 or sage_route and n==0x4dd or dill_route and n==0x840 or oregano_route and n==0x40d)),'Unexpected Myules overrides')
        slots.update(town['events'])
        arrival=dict(arrival,bits=set(town['bits']))
    lines=(folder/"selector/lookups.tsv").read_text().splitlines()
    check(len(slots)==3072 and lines==[
        f"{n:03X}\t{a>>16:02X}\t{a&65535:04X}\t{b&65535:04X}\t1"
        for n,(a,b) in sorted(slots.items())],"Unexpected event routing")
    branch=camp_julian.build(camp_literal.build(english))
    groups=[bits,camp_council.compile_event(branch)["bits"],
            camp_supplies.compile_event(branch,parent[5])[1],camp_julian.compile_event(parent[0])["bits"]]
    groups.extend(info["bits"] for info in camp_literal.compile_events(parent[0]).values())
    if elm is not None:
        groups.extend(info["bits"] for info in elm.values())
    # The pilot uses a separate fallback. Its bytes must not gain English markers.
    moved={address(p) for p in moving}
    for group in groups:
        check(moved.isdisjoint(group),"Overlapping English positions")
        moved.update(group)
    overflow={p for p in parent[5] if 0xef8800<p<=0xef8e00}
    if oregano_route:
        # These six original guard markers use the cursor after each glyph.
        retired={pc+1 for pc in oregano.palace.scene.OLD}
        check(len(retired)==6 and retired<=moved,'Missing prior guard markers')
        moved-=retired
    count=rowan_expansion.exp.verify_markers(folder,moved,overflow=overflow)
    check(count==244226,"Incomplete marker sweep")
    result=dict(sha256=digest,slots=len(lines),probes=count,marked=len(moved)+len(overflow))
    if arrival is not None:
        extra=folder/"markers53"
        check((extra/"sha256.txt").read_text().strip()==digest,"Wrong arrival marker probe")
        # The compiler records the glyph address. The interpreter has
        # consumed that byte when it dispatches with the following cursor.
        expected=bytes(49 if 0x530000+i-1 in arrival["bits"] else 48 for i in range(65536))
        second=bytes(49 if 0x550000+i-1 in audience_marks else 48 for i in range(65536)) if audience else b"0"*65536
        check(expected.count(b"1")==len(arrival["bits"]) and
              (extra/"routes.bin").read_bytes()==expected+b"0"*32769+second+b"0"*65538,
              "Wrong arrival glyph routing")
        if audience:
            result["audience_marks"]=len(audience_marks)
        result.update(arrival_marks=len(arrival["bits"]),arrival_probes=2*65536+3*32769)
    return result


def shots(hero,tavern):
    result=camp_council.shots(hero)
    if hero=="julian":
        result.update({k+330:v for k,v in camp_julian.SHOTS.items()})
        result.update({27179:"supply",27239:"equip",27300:"other"})
    if tavern and hero!="mikhail":
        delta=330 if hero=="julian" else 300
        result={t+delta:v for t,v in result.items()}
    return result


def capture(root,parent,tavern):
    """Move the controller walk, never game state. Separate processes isolate the core."""
    from . import field_dialogue as field
    from pathlib import Path
    import subprocess,os,sys,tempfile,site
    image=build(parent,tavern=tavern,align=tavern)
    for k in ("julian","mikhail","khalid"):
        folder=root.resolve()/r.sha(image)[:8]/("earlier2" if tavern and k!="mikhail" else "")/k
        folder.mkdir(parents=True)
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            src=Path(tmp)/"test.sfc"
            src.write_bytes(image)
            with (folder/"log").open("w") as stream:
                subprocess.run([sys.executable,"-B","-m","tools.juniper_merge",k,str(int(tavern)),
                                r.CORES/"snes9x_libretro.dylib"],cwd=tmp,stdout=stream,
                                stderr=subprocess.STDOUT,timeout=180,check=True,
                                env=dict(os.environ,HOME=tmp,PYTHONPATH=os.pathsep.join((str(r.ROOT),site.getusersitepackages()))))
            check(src.read_bytes()==image,"Cartridge changed during route")
            for f in Path(tmp).iterdir():
                if f.suffix in (".png",".tsv",".json"):
                    f.rename(folder/f.name)
        (folder/"image.sha256").write_text(r.sha(image))


def verify(root,parent,*,save=True):
    from . import camp_juniper, grant_check, latin, batch
    import json
    branch=camp_julian.build(camp_literal.build(juniper_checks.english(parent,mp=True)[0]))
    info=camp_council.compile_event(branch)
    result={}
    runs={}
    for tavern in (False,True):
        image=build(parent,tavern=tavern,align=tavern)
        digest=r.sha(image)
        records={}
        for hero,final in (("mikhail",("B3B","262",128,128,"424850","4850",0)),
                           ("julian",("B3E","253",96,1008,"FCC7F0","C7F0",0)),
                           ("khalid",("85A","262",128,128,"437A58","7A58",0))):
            folder=root/digest[:8]/("earlier2" if tavern and hero!="mikhail" else "")/hero
            _,states=camp_juniper.read(folder,image,hero,shots(hero,tavern))
            check(states[max(states)]==final,"Unexpected route ending "+hero)
            if hero=="mikhail":
                if tavern:
                    check(states==runs[False,hero],"Mikhail changed after tavern integration")
            else:
                gate=10953 if hero=="julian" else 9559
                check(min(t for t,s in states.items() if s[0]=="84E")==gate-60*tavern,
                      "Missed forest exit")
            runs[tavern,hero]=states
            record=camp_council.verify_dialogue(folder,states,info)
            check(record["markers"]==599 and record["lookups"]==21,"Incomplete 852")
            if hero=="julian":
                for name,rows in zip(("supply","equip"),camp_supplies.layout()[61177]):
                    pixels=grant_check.foreground(folder/(name+".png"))
                    seen={(x,y) for y in range(48) for x in range(128) if pixels[(y+31)*256+x+16]}
                    check(seen=={(x,y+16*j) for j,s in enumerate(rows)
                                 for x,y in latin.compose(s,batch.FONT)[0]},"Incomplete supplies")
                for name,(line,rows) in zip(camp_julian.SHOTS.values(),camp_julian.views("default")):
                    ink=camp_julian.check_pixels(folder/(name+".png"),rows,
                                                 {61311:135,61327:47,61343:143,61350:137}[line])
                    if line==61311:
                        check(camp_julian.gaps(ink)==[5,5],"Changed Monika spacing")
            record["final"]=final
            records[hero]=record
        result[digest]=records
    if save:
        (root/"routes.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root,report):
    """Show only the pages checked pixel by pixel on the joined cartridge."""
    import base64
    import json
    folder=root/report["sha256"][:8]
    sections=[("Council",str(line)+chr(97+i)) for line,pages in camp_council.layout().items()
              for i in range(len(pages))]
    sections.extend(("Supplies",name) for name in ("supply","equip"))
    sections.extend(("Julian and Monika",name) for name in camp_julian.SHOTS.values())
    html=["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Juniper · Steam dialogue in one build</title>
<style>body{background:#f6f2e6;color:#173335;max-width:1070px;margin:auto;padding:20px;font:17px/1.5 system-ui}
h1,h2{font-family:Georgia,serif}a{color:#125e54}main{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(min(400px,100%),1fr))}
img{width:100%;display:block;image-rendering:pixelated}figure{margin:0;background:#fffdf6;padding:10px}figcaption{padding-top:6px}
h2{grid-column:1/-1;margin:16px 0 0}summary{cursor:pointer}p{max-width:850px}</style>
<a href="../progress-linden-rowan.html">← Back to the progress report</a><h1>At camp with Julian</h1>
<p>The private 8 MiB experiment combines the Steam tavern dialogue with events 852 through 858.
These are all 22 checked screens from Julian’s controller replay in Snes9x.
Khalid and Mikhail also passed the 13 council screens. All three reached the expected exits.</p>
<p>Julian and Khalid now leave the tavern earlier. Starting their recorded walks 60 frames earlier let them reach camp again. Combat timing still needs review.
For different names, see the separate <a href="../camp-council/index.html">council</a>
and <a href="../camp-julian/index.html">Julian</a> comparisons.</p>"""]
    html.append(f'<details><summary>Verification for {report["sha256"][:8]}</summary><p>'
                f'{report["slots"]:,} event slots and {report["probes"]:,} text rendering checks in Mesen. '
                '<a href="routing.json">Routing</a> · <a href="routes.json">Six playbacks</a></p></details><main>')
    prior=None
    path=folder/"earlier2/julian"
    frames={v:k for k,v in json.loads((path/"core.json").read_text())["captures"].items()}
    for title,key in sections:
        if title!=prior:
            html.append(f"<h2>{title}</h2>")
            prior=title
        raw=base64.b64encode((path/(key+".png")).read_bytes()).decode()
        html.append(f'<figure><img src="data:image/png;base64,{raw}" alt="{title} · {key}">'
                    f'<figcaption>{key} · frame {frames[key]}</figcaption></figure>')
    (root/"routing.json").write_text(json.dumps(report,indent=2)+"\n")
    (root/"index.html").write_text("\n".join(html)+"</main></html>\n")


def review(root,parent):
    verify(root,parent)
    image=build(parent,tavern=True,align=True)
    report=verify_routing(root/r.sha(image)[:8]/"routing",parent,image)
    gallery(root,report)
    return report


if __name__=="__main__":
    import sys
    from pathlib import Path
    from . import field_dialogue as field
    if len(sys.argv)==1:
        from . import rowan_build
        print(review(r.WORK/"juniper-integrated",rowan_build.build()))
        sys.exit(0)
    hero,flag,library=sys.argv[1:]
    tavern=bool(int(flag))
    if tavern and hero in field.WALK:
        field.WALK[hero]-=60
    field.worker(hero,Path(library),shots(hero,tavern))
