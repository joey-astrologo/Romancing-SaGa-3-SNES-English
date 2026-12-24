# Rowan interface text review

[Filter the local comparison](../work/system-fidelity/index.html) · [Read the data](../work/system-fidelity/audit.json) · [Rebuild the report](../tools/system_fidelity.py)

The audit compares **965 installed display records** with the local Steam archive. It makes no cartridge changes. Use exact Steam wording as the starting point for future work. The differences below are review items.

| Result | Records | Meaning |
| --- | ---: | --- |
| Exact | 672 | Same words, punctuation, case, spacing and line breaks |
| Edited | 236 | Other differences, including abbreviations, removed descriptors and one accented character |
| Case only | 3 | MISS, STUN and BLIND use capital letters in the battle sprites |
| Fixed item | 2 | Both item receipts match after substituting the specific item |
| Unmapped | 47 | No confirmed English archive entry in that context |
| Different slot | 5 | The Steam entry at that index represents a different item or place |

A record represents one native slot or one label in a screen context. For example, a technique in Skills and in the battle panel counts twice. Multiple redraws, party positions and reuses of the same battle lettering share a record. These totals measure the listed English fields in Rowan. They cannot measure overall game completion.

## What needs review

- **Skills and Spells**. All 176 skill names and 42 spell names match. Every one of the 103 skill descriptions and 42 spell descriptions differs. The comparison retains the archive’s targeting and attack descriptors. Some descriptions also adapt the effect to the SFC. See [Headsplitter](tech-list.md). The other 73 names have no native help in these lists.
- **Character setup**. All eight default names and all 28 occupation titles match. The roster shortens ages, and the star descriptions are shorter. The confirmation prompt matches wording used elsewhere in Steam, but the contextual entry is system 169. The profile still uses Tech and Spell. Equipment uses the [chosen WP and MP labels](../work/rowan4/crowns/index.html). The Steam equivalent for WP is SP.
- **Battle**. The 32 covered weapons, actions, targets and enemy attacks match. The three graphic words differ only in case. The HP and MP increases match. The WP increase uses WP instead of Steam SP, and eleven growth messages drop “Level”. The [outcome checklist](battle-graphics.md) distinguishes sprite words from icons. The report lists 13 separate status or message candidates without counting them as installed translations.
- **Rewards**. System 339 supplies the template with the native Steam token `{I_NAME}`. The two fixed instances use items 220 and 221 in the archive. System 340 leads with the verb, while the [ordinary SFC payment](reward-aspen.md) starts with `{A_GAINED}`. Both ordinary variants differ. System 341 matches the [overflow warning](wallet-english.md) for the plural. The singular changes the noun in both 340 and 341. The original switch in tense in 341 belongs on the later editorial list. The numbers, inventory, awards and wallet behavior stay untouched.
- **Uncertain mappings**. Thirteen place names and nine items have separate Unity evidence without archive English. The remaining 25 unmapped labels lack a verified equivalent in that context. In particular, unrelated business text does not establish the wording of the field menu’s Funds heading. Four [SFC placeholders](item-review.md) occupy slots used for other Steam items. Maximus’s Base aligns with Unity where the archive index reads Debug. The archive spelling `Bun{e}'s Lair` differs from the Unity and installed accented spelling. The comparison counts this as an edit and keeps the encoding visible.

## Reproduce

Run `python3 -B -m tools.system_fidelity` and `python3 -B -m unittest tests.test_system_fidelity` from the project root. The tool reads the private SQLite database in read-only mode. It uses `work/rowan4/test.sfc` or reconstructs Rowan in memory when the file is absent. The full [Rowan digest](preview-rowan.md) must match. The generated files remain under ignored `work/system-fidelity/`.

The comparison takes installed strings from the matching builders and checks native records, inventory and menu atlases, title graphics, sprites and the growth table. It resolves both pointer levels of all 456 packed skill fields and compares their actual column masks to the Bold text. Separate cell tables cover the 14 earlier fields. The tool checks row alignment before reading the archive, including three kinds of native duplicate names for Khamsin, Hunter’s Fury and Free For All. Contextual system matches are manual correspondences. Japanese spelling differences remain visible. This is a static comparison of the installed assets. It does not establish that every slot can occur in ordinary play.

The [pilot](pilot-fidelity.md) and [subsequent event comparison](../work/steam-fidelity/index.html) cover story text. Custom names, numeric counters, control symbols, cursor graphics, crowns and the shop multiplier are excluded from the interface counts.
