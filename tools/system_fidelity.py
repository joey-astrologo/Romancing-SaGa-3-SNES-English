"""Read-only comparison of installed Rowan interface lettering and local Steam strings."""
from collections import Counter
from contextlib import closing
from html import escape
import json
import re
import sqlite3

from . import action_birch, action_linden, action_willow, aspen_hp, batch, battle_brook
from . import battle_cedar, battle_techniques, battle_weapons, creation_brook, creation_grove
from . import creation_labels, creation_vale, digits_spruce, field_menu, gain_linden, gear_labels
from . import inventory_english as inv, item_review, item_stats, menu_cells, name_entry, party_names
from . import places, regression as r, reward_birch, reward_willow, rowan_crowns, save_labels
from . import shop_prompts, spell_list, status_panel, target_cedar, target_grove, tech_categories
from . import tech_final, tech_list, tech_more, tech_next, wallet_english
from . import popup_english, popup_status, rowan_columns, spell_menu, technique_help, tomahawk, vale_skills
from .remaster import check

ROWAN = "8f3339f39e014a994b900ffd7bb7f6bd70d3c9b8557c8d34c32f18ec145b8732"
OUT = r.WORK / "system-fidelity"
TOKEN = re.compile(r"\{[A-Z][A-Z_0-9]*\}")
NO_MATCH = "No confirmed Steam archive counterpart for this field."


def compare(installed, steam):
    """Never fold case, strip descriptors or normalize punctuation for exact matches."""
    if steam is None:
        return "unmapped"
    if installed == steam:
        return "exact"
    if installed.casefold() == steam.casefold():
        return "case"
    if installed.split() == steam.split():
        return "spacing"
    return "edited"


class Audit:
    def __init__(self, image, db):
        self.image = image
        self.archive = {(c, k): (ja, en) for c, k, ja, en in
                        db.execute("SELECT category,id,ja,en FROM strings")}
        db.row_factory = sqlite3.Row
        self.slots = {(row["category"],row["slot"]):row for row in db.execute("SELECT * FROM slots")}
        self.rows = []
        self.pending = []

    def guard(self, addr, data):
        check(self.image[addr:addr+len(data)] == data, f"Rowan data changed at {addr:06X}")

    def add(self, group, field, installed, ref=None, *, note="", native="", japanese="", unity=None,
            bindings=None, different=False):
        ja, steam = self.archive[ref] if ref else ("", None)
        if ref:
            check(bool(steam), f"No archive text at {ref}")
        # A fixed item receipt substitutes a specific translated name. Keep the original
        # archive token in the record so this cannot pass as a generic renderer.
        expected = steam
        for token, value in (bindings or {}).items():
            check(token in TOKEN.findall(steam), "Invalid fixed token")
            expected = expected.replace(token,value)
        status = compare(installed, expected)
        if different:
            status = "different slot"
        elif status == "exact" and bindings:
            status = "fixed item"
        if not ref and not note:
            note = NO_MATCH
        self.rows.append(dict(group=group,field=field,native=native,japanese=japanese,
            installed=installed,source="%s:%d"%ref if ref else None,steam=steam,steam_ja=ja,
            unity=unity,status=status,note=note,bindings=bindings or {},
            source_tokens=TOKEN.findall(steam or ""),installed_tokens=TOKEN.findall(installed)))

    def system(self, group, field, text, k, **kwargs):
        self.add(group, field, text, ("system",k) if k else None, **kwargs)

    def slot(self, group, category, k, text, *, alias=None, note="", different=False, field=None):
        row = self.slots[category,k]
        self.guard(row["offset"], row["raw"])
        source = row if alias is None else self.slots[category,alias]
        if alias is not None:
            check(row["raw"] == source["raw"], "Alias has different native lettering")
            note = f"Same Japanese bytes as {category} slot {alias}. " + note
        ref = (category,source["slot"]+1) if source["archive_en"] else None
        if ref:
            check(self.archive[ref] == (source["archive_ja"],source["archive_en"]), "Archive ID drift")
        if not different and ref and source["decoded"] != source["archive_ja"]:
            note += " Japanese spelling differs. Check alignment before editing."
        if not ref and row["unity_en"]:
            note += " Unity supplies a separate comparison. Archive English unavailable."
        self.add(group, field or f"{category} {k}", text, ref,
                 native=f'FD:{row["offset"]&65535:04X}', japanese=row["decoded"],
                 unity=row["unity_en"], note=note.strip(),different=different)

    def menus(self):
        labels = inv.reviewed_names(r.rom_bytes())
        table,index,atlas = inv.pack(labels)
        start,cap = inv.atlas_layout(len(atlas))
        self.guard(inv.TABLE,table)
        self.guard(inv.INDEX,index)
        self.guard(start,atlas[:cap])
        self.guard(inv.EXTRA,atlas[cap:])
        for k,text in sorted(labels.items()):
            self.slot("Inventory","items",k,text,different=k in item_review.REPLACEMENTS,
                      note="Native placeholder. Do not substitute a remaster item." if k in item_review.PLACEHOLDERS else "")
        titles = status_panel.titles(self.image)
        for pos,data in status_panel.pack(titles)[:3]:
            self.guard(pos,data)
        for k,text in enumerate(titles):
            self.slot("Titles","titles",k,text)
        self.guard(party_names.TABLE,b"".join(name_entry.encode(t.ljust(8)) for t in party_names.NAMES))
        for k,text in enumerate(party_names.NAMES):
            self.slot("Default heroes","characters",k,text,note="Custom player names excluded.")
        names = places.names(self.image)
        for addr,data in zip((places.TABLE,places.TILES),places.pack(names)):
            self.guard(addr,data)
        for k,text in enumerate(names):
            note = {59:"Steam {e} denotes the accented letter in the Unity spelling.",
                    93:"Steam Debug is a different location. The native name matches Unity."}.get(k,"")
            self.slot("Places","places",k,text,different=k==93,note=note)
        forms = field_menu.formations(self.image)
        for pos,data in zip((menu_cells.TABLE,field_menu.LAYOUT,field_menu.TILES),field_menu.pack(forms)):
            self.guard(pos,data)
        for k,text in enumerate(forms):
            if text:
                self.slot("Formations","formations",k,text,alias=0 if 11<=k<=14 else None)
        self.guard(save_labels.DATA,save_labels.tiles())
        self.guard(shop_prompts.TABLE,shop_prompts.pack())
        self.guard(item_stats.TABLE,item_stats.pack())
        self.guard(tech_categories.DATA,tech_categories.pack()[0])
        self.guard(creation_brook.DATA,creation_brook.graphics())
        masks = shop_prompts.cell_data
        self.guard(creation_grove.LABELS,b"".join(masks(*row) for row in creation_grove.HEADINGS))
        self.guard(creation_grove.STARS,b"".join(masks(sign,4,0)+masks(role,3,0)
                   for sign,role in zip(creation_grove.SIGNS,creation_grove.ROLES)))
        self.guard(creation_grove.WEAPONS,b"".join(masks(weapon,4,0) for weapon in creation_grove.GEAR))
        for pos,data in creation_labels.pack():
            self.guard(pos,data)
        check(rowan_crowns.active(self.image),"Expected the Rowan WP and MP labels")
        self.ui()

    def ui(self):
        def group(name,texts,ids):
            check(len(texts)==len(ids), f"Count changed in {name}")
            for j,(word,k) in enumerate(zip(texts,ids)):
                self.system(name,str(j),word,k)
        group("Field commands",field_menu.COMMANDS,(392,394,393,391,None,395,397,396))
        group("Field headings",field_menu.HEADINGS,(395,None,None))
        group("Skills categories",tech_categories.LABELS,(575,576,577,578,580,579,581,582,583,584))
        group("Gear",(*[v[1] for v in gear_labels.LABELS],"Remove"),(493,494,None))
        group("Shop",("Shop","Items","Buy","Sell","items","In use"),(780,None,782,783,None,None))
        group("Item stats",("Wpn ATK","Skill","DEF","Evade","Phys","Mag","Ailm","Blocks"),
              (455,458,456,None,None,None,None,None))
        group("Damage types",item_stats.TYPES,range(798,806))
        group("Item resistances",[v[0] for v in item_stats.AILMENTS],[None]*8)
        group("File selector",[v[0] for v in (*save_labels.FIELDS,*save_labels.OVERWRITE)]+["Save","Saved."],
              (651,657,192,None,672,675,674,650,None))
        # The confirmation screen keeps Tech and Spell, even after the equipment crown fix.
        stats = [v[-1] for v in status_panel.FIELDS]
        group("Equipment",stats[:3]+list(rowan_crowns.WORDS)+stats[5:]+list(status_panel.SEX),
              (491,492,420,484,483,429,430,432,433,431,436,437,421,422,423))
        group("Profile",stats+list(status_panel.SEX),(163,164,150,157,156,158,159,161,162,160,165,166,151,152,153))
        group("Roster",[v[0] for j,v in enumerate(creation_brook.LABELS) if j!=3],(81,82,150,None,80))
        for j,(age,actor) in enumerate(zip(digits_spruce.AGES,creation_labels.ACTORS[:8])):
            check(self.image[creation_vale.ROSTER+4*j+1]==actor,"Roster order changed")
            self.system("Ages",party_names.NAMES[actor],f"{age} {creation_brook.LABELS[3][0]}",90+actor,
                        note="Age and suffix occupy adjacent fields. Both Steam 20-year entries agree.")
        group("Stars",creation_grove.SIGNS,range(121,126))
        group("Star roles",creation_grove.ROLES,range(126,131))
        group("Signature weapons",creation_grove.GEAR,(137,138,139,140,142,141,143,144,145))
        group("Setup",[v[0] for j,v in enumerate(creation_grove.HEADINGS) if j!=5],
              (120,None,150,151,152,None,136,135))
        group("Use character",[v[2] for v in creation_labels.LABELS],(169,171,170))

    def skills(self, db):
        groups = {}
        for module in (spell_list,tech_list,tech_more,tech_next,tech_final):
            for k,parts in module.fields(self.image).items():
                parts = tuple(parts)
                check(groups.setdefault(k,parts)==parts, "Disagreement on repeated skill")
        check(len(groups)==218, "Skill count changed")
        # Decode both pointers in each packed strip. The initial six skills still use
        # the older whole-cell atlases, which we can also compare directly.
        packed = {int.from_bytes(key[:2],"little"):(key[2],bits)
                  for key,_,bits in rowan_columns.decode(self.image)[0]}
        self.guard(technique_help.TABLE,technique_help.pack()[1])
        self.guard(tomahawk.CELLS,tomahawk.cells())
        self.guard(spell_menu.DATA,spell_menu.pack()[1])
        for k,parts in groups.items():
            if k in (15,17,30,56,110,191):
                continue
            for ptr,count,text in parts:
                check(packed.pop(ptr,None)==(count,b"".join(vale_skills.columns(text,count))),
                      f"Wrong Rowan skill mask at FD:{ptr:04X}")
        check(not packed,"Unclaimed Rowan skill masks")
        review = {row["skill"]:row for row in db.execute("SELECT * FROM skill_review")}
        for k,parts in sorted(groups.items()):
            ptr,_,title = parts[0]
            info = review[k]
            check(info["name_offset"]==0x3D0000+ptr,"Wrong skill pointer")
            group = "Spell" if 170<=k<=211 else "Skill"
            self.slot(group+" names","skills",k,title,alias=105 if k==87 else None)
            if len(parts)==1:
                check(info["help_slot"] is None, "Missed SFC help")
                continue
            check(info["help_offset"]==0x3D0000+parts[1][0], "Wrong help pointer")
            ref = ("skill_help",info["remaster_id"])
            check(self.archive[ref]==(info["ja"],info["en"]), "Wrong archive help record")
            self.add(group+" help",f"{k} · {title}","\n".join(p[2] for p in parts[1:]),ref,
                     native=f"FD:{parts[1][0]:04X}",japanese=info["description"],
                     note="Mapped by skill and native lookup. The Japanese descriptions differ or contain unknown glyphs.")

    def battle(self):
        for _,k,_,text in battle_weapons.NAMES:
            self.slot("Battle weapons","items",k,text,alias=22 if k==255 else None)
        self.slot("Battle weapons","items",17,battle_cedar.BLADE)
        self.slot("Battle actions","skills",27,battle_cedar.SKILL)
        for pos,_,_,text in battle_techniques.TECHNIQUES:
            self.slot("Battle actions","skills",(pos-0xFD27C0)//10,text)
        for key,(ptr,_,_,_,text) in battle_brook.ROWS.items():
            if key=="spear":
                self.slot("Battle weapons","items",57,text)
            elif key=="punch":
                self.add("Battle actions","Punch",text,("skills",1),native=f"FD:{ptr:04X}",
                         note="The unarmed command uses a separate native string.")
            else:
                self.slot("Battle actions","skills",(ptr-0x27C0)//10,text)
        for k,_,text,*_ in (*target_grove.TARGETS,*target_cedar.TARGETS.values()):
            self.slot("Battle targets","enemies",k,text,note="Also used for attacking enemies.")
        for ptr,(k,_,_,text,*_) in action_willow.LABELS.items():
            check(self.slots["enemy_skills",k]["offset"]==0x3D0000+ptr,"Wrong enemy action source")
            self.slot("Enemy actions","enemy_skills",k,text)
        for events in (action_birch.ACTIONS,action_linden.ACTIONS):
            for ptr,(text,_,k,*_) in events.items():
                category = "skills" if ptr<0x31C0 else "enemy_skills"
                check(self.slots[category,k]["offset"]==0x3D0000+ptr,"Wrong action source")
                self.slot("Enemy actions",category,k,text)
        sprites = popup_status.build(r.rom_bytes())
        self.guard(popup_english.START,sprites[popup_english.START:popup_english.END])
        for start,size,_ in popup_status.RECORDS:
            self.guard(start,sprites[start:start+size])
        for k,text,origin in ((315,"MISS","22F9BE"),(317,"STUN","22F9D8"),(318,"BLIND","22FA26")):
            self.system("Battle feedback",str(k),text,k,native="PC "+origin,note="Sprite lettering.")
        for k,text in enumerate((aspen_hp.LABEL,reward_willow.GAIN,reward_birch.GAIN),325):
            self.system("Growth",str(k),text,k,native="FD:9A5E",
                        note="Shared suffix. WP corresponds to Steam SP." if k==326 else "Shared suffix.")
        for j,name in enumerate(gain_linden.LABELS):
            text = name+" Up!"
            encoded = bytes(batch.CODES[c] for c in text)+b"\xff"
            p = 0x3DED91 if j<6 else 0x3A5F93
            check(encoded in self.image[p:p+112],"Missing installed growth text")
            self.system("Growth",str(328+j),text,328+j,native=f"FD:{0x9A00+gain_linden.POINTERS[j]:04X}",
                        note="Solo and party share the abbreviated string.")
        for slot,label in ((220,reward_willow.ITEM[1]),(219,reward_birch.ITEM)):
            name = self.slots["items",slot]["archive_en"]
            self.system("Receipts",name,reward_willow.ITEM[0]+"\n"+label,339,
                        native=f"FD:9A72 + items {slot}",bindings={"{I_NAME}":name},
                        note=f"Fixed tiles for items:{slot+1}. No arbitrary item substitution.")
        for singular,suffix in ((False,reward_willow.GOLD),(True,reward_birch.GOLD)):
            condition = "1" if singular else "plural"
            self.system("Payments","ordinary "+condition,"{A_GAINED} "+suffix,340,native="FD:9AA4",
                        note="Amount first. Steam uses the plural even for 1." if singular else "Amount first.")
            currency = "aurum," if singular else "aurums,"
            self.system("Payments","overflow "+condition,
                        "You receive {A_GAINED} "+currency+"\n"+wallet_english.MESSAGE,
                        341,native="FD:9AB0 + FD:9ABD",
                        note="Steam uses the plural even for 1." if singular else "Review tense later. Source retained.")
        for k in (305,306,307,308,309,310,311,316,319,342,343,355,356):
            note = {316:"Sidestep without lettering in the tested evasion.",
                    319:"Stars in the tested confusion cases."}.get(k,
                    "No separate English status label verified." if k<315 else "Unconfirmed message path.")
            ja,en = self.archive["system",k]
            self.pending.append(dict(source=f"system:{k}",steam=en,steam_ja=ja,note=note,
                                     source_tokens=TOKEN.findall(en)))


def audit(image):
    check(r.sha(image)==ROWAN,"Expected the frozen Rowan cartridge")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        result = Audit(image,db)
        result.battle()
        result.menus()
        result.skills(db)
    rows = result.rows
    check(len(set((x["group"],x["field"]) for x in rows))==len(rows),"Duplicate field")
    return dict(sha256=ROWAN,counts=dict(Counter(x["status"] for x in rows)),
                rows=rows,pending=result.pending,
                controls=["Name keyboard letters, space and punctuation", "Cursor and crown graphics",
                          "Quantity multiplier x (system:806)", "Counters, icons and damage digits"])


def render(data):
    """No external resources. All strings read from private sources are escaped."""
    rows,counts = data["rows"],data["counts"]
    result = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rowan · Steam text review</title>
<style>
*{box-sizing:border-box}body{margin:auto;padding:2rem 3%;max-width:1500px;font:16px/1.5 system-ui;color:#19323c;background:#faf9f5}
h1{font:42px/1.1 Georgia,serif;margin:.4em 0}p{max-width:90ch}a{color:#0c626a}
nav,section{display:flex;gap:12px;align-items:center;flex-wrap:wrap}section{margin:1em 0}
button,select,input{background:white;padding:10px;border-radius:6px;border:1px solid #96aeba;font:inherit;color:inherit}
button{cursor:pointer}button:hover,button[aria-pressed=true]{background:#20475e;color:white}
input{flex:1;min-width:14em}table{width:100%;table-layout:fixed;border-collapse:collapse;background:white}
td,th{padding:13px;vertical-align:top;overflow-wrap:anywhere;text-align:left;border-bottom:1px solid #dbe3e0}
th{background:#203c49;color:white;position:sticky;top:0}td:first-child,th:first-child{width:21%}
small,code{display:block;font-size:13px;color:#506672}span{white-space:pre-wrap}
b{color:#a13b1e}tr[data-status=exact] b{color:#21644d}
details{margin:1em 0}summary{cursor:pointer}details li{margin:.4em}
@media(max-width:700px){td,th{font-size:14px;padding:6px}small,code{font-size:11px}h1{font-size:31px}}
</style><body><small>ROMANCING SAGA 3 &nbsp; / &nbsp; ROWAN &nbsp; / &nbsp; LOCAL REVIEW</small>
<h1>Steam text comparison</h1>
<p>Compare the English lettering in Rowan with the original Steam archive. Exact matches preserve
case, punctuation, spaces and line breaks. Menu labels count by context. The same skill repeated
on several pages counts once. <a href="audit.json">View the data</a></p>''',
        f'<code>SHA-256 {data["sha256"]}</code>',
        '<details><summary>How to read the comparisons</summary><p>FD addresses point to native records. '
        'PC values are file offsets. System labels use a contextual match. The Japanese lines help '
        'check that the two games mean the same thing. Fixed items match after binding one name to '
        'the Steam token. Different slot marks a different item or place at the same index. '
        'Unmapped means no confirmed English archive equivalent. Unity is a separate reference.</p>'
        '<p>The source text remains unchanged. Amount tokens stand in for digits, and the singular '
        'variant is selected only at 1. The tense in system 341 remains an editorial review item.</p>'
        '</details>',
        '<details><summary>Unverified outcomes and separate controls</summary><ul>']
    for x in data["pending"]:
        result.append('<li>'+escape(f'{x["source"]} · {x["steam"]} — {x["note"]}')+'</li>')
    result.append('</ul><p>Excluded controls and symbols include '+escape(", ".join(data["controls"]))+'</p></details><nav>')
    for status,n in (("all",len(rows)),*counts.items()):
        result.append(f'<button data-filter="{status}" aria-pressed="{str(status=="all").lower()}">{n} {status}</button>')
    result.append('</nav><section><select id="group" aria-label="Display group"><option value="">All groups</option>')
    for group in sorted({x["group"] for x in rows}):
        result.append(f'<option>{escape(group)}</option>')
    result.append('''</select><input type="search" id="query" placeholder="Find an ID, token or phrase" aria-label="Find text">
<output id="count"></output></section><table><thead><tr><th>Context</th><th>Rowan</th>
<th>Steam archive</th><th>Review notes</th></tr></thead><tbody>''')
    for x in sorted(rows,key=lambda x:x["status"]=="exact"):
        group,status = escape(x["group"]),escape(x["status"])
        result.append(f'<tr data-group="{group}" data-status="{status}"><td>{group} · {escape(x["field"])}'
                      f'<code>{escape(x["native"])}</code><b>{status}</b></td>')
        for key,jp in (("installed","japanese"),("steam","steam_ja")):
            result.append("<td>")
            if key=="steam":
                result.append(f'<code>{escape(x["source"] or "—")}</code>')
            result.append(f'<span>{escape(x[key] or "")}</span><small lang="ja">{escape(x[jp] or "")}</small></td>')
        result.append(f'<td>{escape(x["note"])}')
        if x["unity"] and x["unity"] != x["steam"]:
            result.append(f'<small>Unity · {escape(x["unity"])}</small>')
        result.append("</td></tr>")
    result.append('''</tbody></table><script>
const records=[...document.querySelectorAll("tbody tr")].map(row=>[row,row.textContent.toLowerCase()]);
const buttons=[...document.querySelectorAll("button")], group=document.querySelector("#group"),
 query=document.querySelector("#query"), count=document.querySelector("#count");
let statusKey="all";
function refresh(){
 let n=0;
 for(const [row,text] of records){
  row.hidden=(statusKey!="all" && statusKey!=row.dataset.status) ||
   (!!group.value && row.dataset.group!=group.value) || !text.includes(query.value.toLowerCase());
  if(!row.hidden)n++;
 }
 count.textContent=n+" records";
 for(const b of buttons)b.setAttribute("aria-pressed",String(b.dataset.filter==statusKey));
}
for(const b of buttons)b.onclick=()=>{statusKey=b.dataset.filter;refresh()};
query.oninput=group.onchange=refresh;
refresh();
</script></body></html>''')
    return "".join(result)


def main():
    path = r.WORK/"rowan4/test.sfc"
    if path.is_file():
        image = path.read_bytes()
    else:
        from . import rowan_build
        image = rowan_build.build()[1]
    data = audit(image)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"audit.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n", encoding="utf-8")
    (OUT/"index.html").write_text(render(data),encoding="utf-8")
    print(len(data["rows"]),data["counts"])


if __name__ == "__main__":
    main()
