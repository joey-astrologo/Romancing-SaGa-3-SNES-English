# Weapon skill names after mastery

[Compare every weapon in both menus](../work/weapon-skill-audit/paired/index.html) · [View the ID and capture ledger](../work/weapon-skill-audit/paired/report.json)

**Learning additional techniques exposes 29 more Japanese skill names in the earlier Inventory trial.** The private repair covers all 38 distinct skills referenced by weapon records. The [previous comparison](item-help-trial.md) had already shown nine in English using Katarina’s opening mastery flags.

## Native selection

C5:6A9B handles inventory and C5:6AA6 handles equipment. The common dispatcher sends item IDs 8–79 to the weapon panel. For each of these 72 records, C5:6BE7 reads two possible skill IDs from FE:0002 plus four times the item number. FF means no skill in that slot. Thirty-two records have no skills, 29 have one and 11 have two. That leaves 51 references across 40 weapons.

C5:4957 tests the corresponding bit in the party mastery table. For a skill ID `k`, the address is `7E:F50A + (k >> 3)` and the mask is `0x80 >> (k & 7)`. The panel skips unknown skills and preserves the order of the others. When only the second skill is known, it occupies the first row. The panel tests the party flag independently of the selected actor’s equipped technique list.

The [audit](../tools/weapon_skill_audit.py) verifies the ten-byte SFC records at FD:27C0 plus ten times the skill ID against the private database and matches each occurrence to Steam `skills` row `k + 1`. Quick Draw uses the [reviewed glyph match](tech-more.md) for ID 89. The trial preserves archive spelling, including Serpentsvard.

## Private repair

The [fallback helper](../asm/weapon_skill_audit.asm) runs only after the earlier nine-name lookup misses. A four-byte jump at 5A:00CC enters 5B:0000. The helper checks the full source pointer after a low-byte lookup, sends the matching 640-byte Bold mask to the existing ten-cell buffer, and otherwise keeps the Japanese reader. It uses 5B:0000–4B7F including lookup tables. The 29 added names fit in their original 160-pixel rows. No item tables, skill records, mastery logic or panel dimensions change.

| Cartridge | SHA-256 |
| --- | --- |
| Private Inventory join | `799401337d2bdb73ab25411c0abfd3bd0d388a3be027a534c24ec31b21e2dc91` |
| Extended label trial | `61525b1d5ea1cce7c3ae2bb04c3a57553cfc76d62f200531243e77ca9c9d5154` |

## What the comparison covers

Two independent Mesen boots reach frame 16890. The [fixture](../tests/mesen/weapon_skill_audit.lua) first shows Katarina’s actual Masquerade and Alarm. Only then does it supply test gear, bag stacks and matching mastery bits to both cartridges. All selections and redraws use the original controller routines. The 97 screenshot pairs cover that opening panel, 40 equipped weapons, the same 40 inventory entries and 16 inventory checks with no skills or only second skills enabled.

The verifier compares all 135 mastery tests, the native heights, 111 skill draws and the corresponding Japanese and English ink. All 691 shared events occur at matching frames. The earlier trial makes 78 extra calls to the Japanese reader, including repeated skill IDs. The extended trial makes none. All 97 state samples match, including 1,344 bytes of party, inventory and mastery data, the sampled random state and the window HDMA table. Twenty-one screenshot pairs show different known walking poses. Other pixels outside the new labels match.

Assisted mastery establishes the display path. It does not establish which combinations can be acquired naturally. This comparison samples settled screens. Timing after returning to the field, intermediate frames, other emulators and hardware need separate checks. Battle commands and announcements use other readers.

## Recheck

Run `python3 -B -m tools.weapon_skill_audit` to verify retained evidence and regenerate the private gallery. Run `python3 -B -m unittest tests.test_weapon_skill_audit` for the focused checks. The following records a fresh comparison in a new directory.

```python
from tools import weapon_skill_audit as audit

base = audit.CART.read_bytes()
folder = audit.ROOT / "repeat"
audit.replay(folder, base)
audit.gallery(folder, audit.verify(folder, base))
```

For isolated integration, `audit.apply(base)` returns the checked trial bytes. `audit.edits(base)` returns only the jump and the extension bank payload. Apply those to the exact Inventory parent before other experiments, or verify the original contents of both regions before overlaying them into a compatible join and recomputing both checksums.
