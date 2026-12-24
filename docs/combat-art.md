# Forest spell command and combat graphics

[Command and status captures](../work/combat-art/index.html) · [Punctuation choices](../work/combat-art/spacing.html) · [Separate JP to MP experiment](combat-mp.md) · [Previous status checks](popup-outcomes.md)

This private experiment starts on Inventory `79940133…`. It changes Thomas’s Squall command and the corresponding spoken announcement for his observed position in Julian’s opening. The exact Steam skill name is Squall. Slot 191 contains スコール in both the Japanese script and archive. The SFC ten-byte record starts at FD:2F36.

## What appeared in combat

The three known popup words still use the tested English assets. The checker compares the four shared MISS and STUN records plus the three BLIND records against the English popup implementation. The ordinary attack branch additionally observes all 60 frames of sprite RAM around STUN, including all three moving letters. Its settled image at 10940 matches in full. Mesen’s asynchronous screenshots can catch different bounce positions at identical capture ticks. The sprite RAM sequence is the timing reference.

The earlier icon inventory left five top-left tile IDs open. The current runs identify all five from actual sprite RAM, palette, video data and screen pixels. The 16 observed starts in this block now all have a known use. Other graphics blocks and other uses of the same IDs remain open.

| Hex IDs | Trigger and evidence |
| --- | --- |
| 00, 02, 04 | Zs from Hypnosis in the earlier status checks |
| 06, 08 | Learning a Feint evasion in the earlier checks |
| 0A, 0C, 0E | Hearts from Gaze in the earlier checks |
| 20, 22, 24 | Stars for paralysis and confusion, distinguished by palette |
| 26, 28, 2A, 2C | Glinting glasses over Khalid while blind, assisted |
| 2E | White glove in Thomas’s command list, controller only |

For the glasses test only, the observer sets 7E:2286 to 80 hex at 10400. Actor 04 starts with a clear status. On 10790 the write at C1:BF6C sets 1140 to 02 instead of 00. The game indexes C1:BCAB, reports the animation at C1:BD94, and presents 52 sprite frames at x162 y123 in slot 2. The glove uses slot 1 at x6 y32. Each route compares 89 complete sprite, palette and 2 KiB video snapshots. The source bytes match 26F200–26F9FF. The tests reconstruct 139 opaque glove pixels and 40 opaque pixels for each pair of glasses. These icons require no translation.

The earlier successful Feint cases moved the character aside without a word. Confusion produced stars. No distinct SFC Evade or Confuse lettering has been established. Keep those questions open for other skills.

## Squall

The [private code](../asm/combat_art.asm) intercepts the existing short command path at FF:E634 and the announcement fallback at FF:EE90. The extra code and strips occupy 5B:5000–52FF on the expanded image. Other callers continue through the previous dispatch. The original item-action sites remain intact. The spell panel uses unchanged four-cell geometry and Bold mask. The speech path renders the original message first, replaces its two tile rows and moves the next origin left by one native 14-pixel cell. The game then draws its own exclamation mark at x190. The one- and three-pixel variants differ only in the horizontal offset of the same 181 lettering pixels and the resulting cartridge checksums.

The three power-on replays use ordinary controller input and compare 2,800 combat samples per pair through 13200. Each contains battle actors, party records and the two bytes at 0914. The longer state trace and event logs agree through 15101. Thomas opens the spell menu at 10570 with 6 spell points, spends one at 11181, and both enemies have zero HP at the reward read on 12335. The verifier checks complete 12 KiB staging buffers before and after the command and speech, all 183 battle log rows with just 22 known cursor adjustments, and both complete screenshots. A second branch from the same checkpoint uses ordinary attacks and preserves all recorded labels and combat samples. This does not establish other formations, casters or every possible RNG path.

## Reproduce locally

Use the private Inventory image, Japanese Rev 1, the remaster database, WLA, Pillow and Mesen. Run the following from the repository root with a new output directory. The twelve processes run one at a time.

```python
from tools import combat_art as art
image = art.CART.read_bytes()
root = art.ROOT.with_name("combat-art-repeat")
art.replay(root, image)
print(art.gallery(root, image))
```

Use `art.verify(art.ROOT, image)` for offline rechecks and `python3 -B -m unittest discover -s tests -p 'test_combat_art.py'` for focused tests. All trial changes stay outside published builds.
