# Redwood · Tatyana and the Myules ferry

[Combined comparison](../work/redwood/trial/index.html) · [Story tracker](../work/story-map/redwood/index.html) · [Verification](../work/redwood/trial/results.json) · [Hardware route](hardware-redwood.md)

This private 8 MiB trial combines Hemlock with the third street encounter, all eight alias labels, compact party HP and LP for those aliases, the Myules ferry, three local conversations and Kick. The original slots, name IDs and save format stay in place. The verified standard 4 MiB ROM and IPS remain [Juniper Events](preview-juniper-events.md).

## Evidence

* [Recruitment](myules-third.md) adds 23 Steam records across 18 events. The combined replay matches all 17 earlier recordings, including the eight alternate rolls and the assisted refusal. The first natural recording follows Katarina through recruitment to Pidona.
* [Ferry](myules-ferry.md) matches 11 Steam records. One is empty, so ten count toward English coverage. Both destinations keep the same arrival frames and the same two people with 2,100 aurums. The alternate ticket checks select Leave. They do not establish the outcome of either special voyage. The extra pause in the girl rumor needs another A press.
* [Save compatibility](myules-saves.md) covers 96 reloads before composition. Redwood adds three natural saves, three restarts and 24 imports. The [menu comparisons](hemlock-aliases.md) cover two adjacent IDs as well as the eight aliases. bsnes can select different names on repeat runs.
* [Kick](hemlock-kick.md) appeared 16 times in the forest recordings and [twice in the throne room](redwood-boss.md). The changed title has equal 14-pixel margins. Temporary graphics and stack differences in the palace settle by frame 71,148. The 68 visibly changed frames differ only in the title.
* [All 42 spells](../work/redwood/trial/spells/index.html) retain the ten-pixel cutoff and three pixels before the exclamation mark. The 334 shifted brightness writes relative to Beech match Hemlock exactly. All shifts stay in vertical blank.
* All 360 paired forest exits agree. The 238 camp screens, 64 joins, 45 pub pictures and 88 gate and palace pictures match. The general battery suite covers 12 boot conditions, nine writes, 27 restores and six name imports independently of the new alias tests.
* The tracker uses real directory and marker traces. It counts 331 Steam records in 116 events and 101 scripts reached, 54 with English. It excludes assisted branches. There are 1,458 further unique matches to investigate. The total script count remains unknown.

## Open work

The current trial can show broken lower category names after opening Equipment and then Skills. This also happens on earlier cartridges. The [repair](redwood-skills.md) has separate evidence. Formation, several enemy actions and Pidona are still incomplete. Hardware remains untested for Redwood. Use the [private test procedure](hardware-redwood.md) with fresh saves.

## Reproduction

The source images are digest checked. The two matched controls exclude only Kick or only the ferry. The build checks for collisions in both application orders. Recheck the saved emulator evidence and create a verified private copy using the following commands.

```sh
python3 -B -c 'from tools import redwood as w; w.prepare()'
python3 -B -m tools.redwood_preview --stage
python3 -B -m unittest discover -s tests -p 'test_redwood*.py'
```

The expected SHA-256 is `dfb1523e37c92166b6f4c46e321e0d446baa5103a188fdaf30129ef04454e1e6`. The staged ROM is for local testing only.
