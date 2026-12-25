# Army awards on Rosemary

[Default-name captures](../work/oregano-menu/victory/paired/index.html) · [Edited names](../work/oregano-menu/victory/edited/aligned/index.html)

These are private studies. Rosemary stays unchanged. The earlier edited layout changes a later battle outcome. See the [corrected timing study](oregano-menu-phase.md) for the replay and repair.

## Native callers and words

The only direct C3 call to 4518 is at DE6B. The procedure tests the high bit of 7E:F4A3 and compares 7E:F000 with 7F:6F04. C3:4532 chooses battle string 43 initially. C3:457D can choose 45 or 47. Subsequent awards can use 44, 46 or 48. The two direct calls to the announcement at 4661 are at 4657 and 46B6. The latter can announce 48. The announcement loads the script at FA:B273. C3:1CD7 indexes the message table at FD:C000 and adds C200. The adjacent table words at FD:C056 select FD:C6C9–C6FD for 43. No control-flow or acquisition instruction changes.

C3:4608 inspects categories at EF:D539. The first 13 entries at EF:D53C have eleven distinct IDs. Slots 32 and 42 occur twice each. The code records the learned bit at 7E:FADE before the call at C3:4657. These are decimal slots. The live results in Khalid's two army fights are 42 (Rear March) and 32 (Swift March), matching the Japanese labels and Steam army_orders 4 and 27. For the other nine IDs the assisted cases replace 034A after selection, exercising the display path only. They cannot prove how each is awarded in normal play. In particular Withdraw Attack is 89 pixels in the six-block 84-pixel row.

The local Steam battle entry 43 says “$3c$01 develops a new strategy from the battle!” followed by “Attack strategy $38 is added to the book!” The trial keeps the words, case and punctuation, the original timed wait, the two live substitutions and the closing input pause. It moves the line breaks. The 53-byte SFC message remains in place. Only the renderer can temporarily substitute the alternate continuation. C3:0D25 expands the leader, C3:0C9D expands the learned strategy, and C3:0F25 consumes the masks. Each original strategy slot occupies six cells. In this window 03ED is zero and cells advance by 14 pixels. Using the 16-pixel orders here drops columns.

## Isolated default-name proof

The overlay requires Rosemary 49e1a595. The two guarded jumps at 68:BC9B and 68:D026 redirect the existing reader. Its new storage is within 69:A100–B8FF, checked against the original mirror and addresses. The alternate stream starts at 69:A500. An initial filter narrows the actor and order combinations. The code checks FD:C6C9, slot 32 or 42, and all eight native Khalid bytes before selecting English. The original four leader cells contribute to the joined first line. The final mask restores FD:C6FC before the wait command. This matters because fetching the final pause from slow ROM had changed the subsequent campaign.

For trial 629fdf22 the power-on Snes9x pair matches all 49,130 field samples. In 19,700 sampled battle frames 7E:F000–FFFF, active strategy, leader and width mode agree. Raw WRAM differs, including graphics, transient stack data, source cursors and the timing-dependent idle loop. The two full-memory logs are pinned separately. The random byte and cursor at 0361–0362 can differ during the notices. Both agree again at the original input waits on frames 36,126 and 48,931. Every other field screenshot matches. All five award screenshots verify exact Bold foreground pixels and the unchanged surroundings. Eleven assisted checks match all 2,521 full WRAM samples. Two of those demonstrate a pre-existing limitation when native battle text reads English keyboard codes as Japanese. No edited-name fix is included in the default-only image.

## Repeat

Use a fresh directory for each recording and retain both reference ROMs locally.

```python
from tools import oregano_menu_victory as v
base = v.rosemary.read()
image = v.apply(base)
root = v.ROOT / 'paired'
v.replay(root, base, image)
v.verify(root, base, image)
v.gallery(root)
```

The verifier can run on retained data without replaying. The emulator observations use Snes9x 1.63 with initial FF SRAM and the existing campaign inputs. No hardware or alternate emulator claim follows.
