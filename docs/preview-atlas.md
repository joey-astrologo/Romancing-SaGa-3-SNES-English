# Atlas preview

[ROM](../build/latest-build/RS3-English-Atlas.sfc) · [IPS patch](../build/latest-build/RS3-JP-v1.1-to-English-Atlas.ips) · [Screenshot gallery](../work/atlas-preview.html) · [Verification report](../work/atlas3/results.json)

Open **RS3-English-Atlas.sfc** directly, or apply the IPS once to a clean, headerless Japanese Rev 1 image. Keep separate saves for this partial translation. The [Field build](preview-field.md) is still available.

## What to try

- Start with Katarina. Once you can walk, press **Select**, then choose **Equipment** to see her title, defenses and attributes. Press **B** to return or **A** to view her equipment. The character creation profile still uses Japanese.
- With Julian, check **Location** in the party menu in Sinon Woodlands. Save, restart and look at the location on the file screen. After the first forest fight, select **Spells** and choose **Thomas**. Squall and its description use Bold. The help is shortened to fit the original eight cells. This was the only populated spell in the opening party.
- Continue to the war camp, or start as Mikhail. After the exchange about the Tornado, the request to escort Monika to Loanne plays in English across three pauses.

## Place records

The [builder](../tools/places.py) compares all 256 original ten-byte records with the local database. IDs 0–93 use the remaster’s Unity entries. The Japanese strings agree in 92 cases. At 67 the remaster adds の to the tower interior label. At 81 the directional particle on the Podorui road changes from katakana ヘ to hiragana へ. We accepted both. Unity also preserves the accent in Buné’s Lair and pairs the Japanese name in row 93 with Maximus’s Base. The archive’s English column says Debug at that index. The remaster’s Phantom Maze at 94 has no SFC equivalent here. The other 162 SFC records keep the original reader.

Both calls generate the same doubled ID in direct-page offset 38. The [reader](../asm/places.asm) dispatches at C5:CEDB for a file or C5:D813 for the live party. Loanne Palace uses the earlier Field drawing routine. The other 93 names use a 3,532-byte directory and tile lists in E2 and 5,624 bytes of shared 8 × 8 patterns in CC. A zero offset repeats a blank pattern through the right edge. Interior blanks have a separate nonzero offset. The copy writes only plane zero of the 640-byte row. Matriarch Mausoleum is widest at 112 of 160 pixels.

The [location replay](../tools/place_check.py) temporarily substitutes one ID at the point of each read. It restores the original byte before the display call. Each of the 512 cases checks the entire output row against Bold or a paired original reader. The gallery includes two assisted examples. They demonstrate rendering and do not establish reachability.

A separate [controller test](../tools/forest_save.py) visits Sinon Woodlands, writes Julian’s six-member party to the first slot, starts a new Snes9x process and loads that file. It checks the map, name, party size, HP, save bytes and seven screen pairs. The 8 KiB saves match with and without the new reader.

## Remaining issues

- [Party details](status-panel.md) take two extra frames to draw. A character switch briefly exposed Japanese labels for two to six frames in the six-member test. The final panel uses English. Character creation follows the original startup path.
- [Squall](spell-menu.md) covers the menu name and help. Later spells and battle announcements still need work. Many other menus, dialogue and graphics are also untranslated.
- The [camp request](camp-continued.md) uses live place and actor lookups. A small gap remains before Monika. The final input wait starts three frames later with her default name and four with the two edited names tested. A very early tap can be missed. All replayed inputs resumed on the original frames.
- The build stays at 4 MiB. The existing dialogue pools have 4,231 bytes left across seven spans. Storage checks cover the known allocations and the tested routes. Physical SNES and FXPak Pro testing remains open.

[Run the checks](regression.md#atlas-preview) · [Project plan](../PLAN.md)

| File | SHA-256 |
| --- | --- |
| ROM | `1a56d0ae87709776a48939e26496b4d5eb0e05f2c713092a002f7f3efb848256` |
| IPS | `c87dee14d77e07c93e291a030adf884878454bc95554eb8ff3137f253a83508d` |
