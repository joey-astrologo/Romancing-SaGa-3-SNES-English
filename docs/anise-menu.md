# Party and Equipment · Companion names

[Clove comparison](../work/anise-menu/checked/index.html) · [Results](../work/anise-menu/checked/results.json) · [Menu builder](../tools/anise_menu.py) · [65816 reader](../asm/anise_menu.asm) · [Mesen inputs](../tests/mesen/anise_menu.lua) · [Tests](../tests/test_anise_menu.py)

The [number review](cinnamon-menus.md) covers the common party paths, including the eight protagonists and the [dessert aliases](hemlock-aliases.md). The original Equipment signs and Events journal have separate layout studies. Other companion name IDs still used Japanese names and the original 16-pixel HP and LP spacing. The left side of the field menu and the name above Equipment, Skills and Spells now use the same Bold font as the protagonists. The party list uses the existing fixed 10-pixel figures for those companions.

## Source and presentation

The trial covers **25 name records**, slots 8–32. Each original record in FD:14C0–1587 matches the Japanese Steam Unity name. Two names use a full-width space in the archive where Unity uses ＿. The English names agree between archive and Unity with two exceptions.

* Slot 9 uses Unity’s **Young boy**. The archive reads **Young Boy**.
* Slot 32 uses **Tyrese** from Unity. The archive has no name here.

This is a record count. Two Robin entries use identical text, and the exercise does not establish that every record can be recruited. Slot 41 is a useful boundary. Its SFC text says サジタリウス, while the archive associates Charl with that number. It retains its original display. The eight dessert identities remain slots 33–40.

The [widest case](../work/anise-menu/checked/sweep/trial/4455.png), Bai Meiniang, takes 67 pixels in a 96-pixel allocation. The original 128-pixel name packet has 32 pixels reserved for the party’s HP and LP graphics. No name is shortened. The previous lead-name comparison, custom renderers, battle and dialogue code, original names and stored values stay intact.

## Reader

The checked overlay starts from [Clove](clove.md) `5fa6fbe6`. Its SHA-256 is `15779718f9ed8d538cbe987f6b787fa23fc597ec60641a62807a98c83dac16d8`.

* The alias fallback at 5D:9053 calls the new code only after the earlier hero, typed-name and dessert checks. It accepts exactly eight bytes from an aligned FD record in the specified interval. Other names return through C5:DE2D. Slots 9 and 17 contain two and one double-byte Japanese glyphs respectively. Their reader accounts for the small difference in native draw time.
* The new code occupies 4B:8000–8075 and the 25 masks occupy 4B:8200–B3FF. The implementation checks the entire span against the Japanese mirror. Seven matching instruction patterns are unchanged stock byte sequences at physical offsets 1D986B, 25E5CF, 3A065C, 3E39A9, 65E5CF, 7A065C and 7E39A9. The tested control paths read none of the new range. The sweep checks every transferred byte address and the source instruction in the trial. Other computed pointers are outside this evidence.
* The compact-digit lower bound at 5E:709B now admits companions from slot 8. Existing guards reject a lead in this range, an oversized HP value and an invalid party index. Upper bound, letter masks and map updates remain compatible with the dessert path.

## Paired menu runs

The driver boots a real save made after Tatyana joins Katarina at Myules. On the sweep it replaces only the companion ID in working memory, then uses the controller to open and close the party menu 35 times. Tatyana's sprite, appearance and 65 HP and 10 LP remain visible. The original and translated recordings agree on 7,343 state samples and 12,304 screen brightness writes by frame and scanline. Seventy matched snapshots check party bytes and the full 64 KiB of VRAM, including inactive map buffers after exit. Each of the 35 name uploads and visible fields is checked separately.

Eight more pairs use slots 7, 8, 9, 17, 24, 32, 37 and 41. The Souffle case, 37, is the original unmodified save. Each route opens the party list, status, Equipment, Skills, Spells and Formation, returns to the list and closes it. Each compares 2,681 state samples, 4,952 brightness writes, six name draws, 46 VRAM and party snapshots, ten screenshots and unchanged battery RAM. Formation has no additional name on this route. The verifier accepts a screenshot only when both images agree at the same animation phase, up to three frames either way, after checking the expected name and number pixels. State, VRAM and brightness checks use exact frames. Individual brightness writes moved by −202 to +72 master clocks within the original scanline. None changed frame or scanline. These observations concern the exercised menu paths and the documented assisted setups.

## Two Anise checks

[First combined gallery](../work/anise/field/roster/index.html) · [Narrower hook](../work/anise-menu/clean/index.html) · [Comparison data](../work/anise-menu/clean/hooks.json)

The first joined recording compares `0cc305a2` without the menu change to `490cefee` with it. One control recording, slot 32, drained two brightness writes and one state callback after the explicit Mesen stop at 3,360. The verifier checks those three extra records exactly and reports them separately. The measured interval still ends at 3,360.

A second check boots three unmodified Clove batteries in Snes9x. Ordinary inputs load a single Katarina, open the party list, select her, open Equipment and the slot picker, back out and return to the field. The files contain the original name, ABC and the legacy Japanese name あいう. The checks compare 960 WRAM samples per file, all six captures on each side, exact name and actor bytes, five full RAM snapshots and the original battery contents.

On `490cefee` all 18 screens, save contents, menu graphics buffer, party state and sampled RNG and position agree. The default and ABC files match across the entire 128 KiB of WRAM on every frame. The legacy save differs on 379 frames. The verifier pins both complete sequences of memory hashes and checks a separate recording of all RAM samples. Outside 1F56–1F7A the only differences are one byte at 120A on frame 801, 1208 on frames 802 and 803 and 0638 on frame 810. All five settled RAM snapshots match. The changed timing comes from taking the longer Japanese fallback when the lead's name comes from RAM.

The alternative `d1104c96` keeps the earlier non-FD fallback at 5D:9053. Only the branch at 5D:901A after the FD and length checks can reach a jump at 5D:905A. Its identical three-file test matches all 2,880 WRAM samples. This variant uses the same control recordings for the two-member menu comparisons. The hook comparison also requires identical full Mesen traces, name packets, VRAM dumps, party snapshots, SRAM and 115 matched screens across the two candidate versions.

## Reproduction

Use `python3 -B -m unittest tests.test_anise_menu` for the existing evidence. For new recordings, keep each result directory separate.

```python
from tools import anise, anise_menu as t
parent = t.base()
standalone = t.apply(parent)
t.replay(t.ROOT / 'new', parent, standalone)
t.gallery(t.ROOT / 'new', parent, standalone)

control = anise.read('no-roster')
first = anise.read()
narrow = t.apply(control, clean=True)
t.record_joined(t.ROOT / 'first-repeat', control, first)
t.record_joined(t.ROOT / 'narrow-repeat', control, narrow)
```

For a further overlay, `t.edits(image, clean=True)` exposes the changed ranges. `t.verify_joined(folder, control, image)` checks the exact composition and both emulator suites. The only permitted whole-RAM exception is tied to the first two specific joined digests and its pinned recordings.
