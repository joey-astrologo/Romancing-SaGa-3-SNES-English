# Godwin’s hideout and the rescue

[Paired screenshots](../work/larkspur-rescue/89398f01/index.html) · [Script builder](../tools/larkspur_rescue.py) · [Previous cave study](larkspur-cave.md)

These three scripts add eight provisional Steam records on Geranium c95ce86d. Each check encodes the Japanese source using the original glyphs, name tokens, breaks and control bytes, then validates the words and manual page breaks against Steam. The SFC hardcodes Monika’s name in 47341, where Steam uses her NPC slot. That slot must read Monika. The earlier 4AB script remains unchanged. The overlay has SHA-256 89398f018432ba67300e5cd71fca74a46793f9d764cf43027bf99800cd50eebf.

| Script | Steam records | Script location, exclusive end | Cosmos markers |
| --- | --- | --- | --- |
| 4A5 | 47293, 47300, 47305 | 75:66F8–6800 | 74:B92F, 34 bytes |
| 4A6 | 47327, 47341, 47355, 47363 | 75:8000–82BA | 71:AD10, 88 bytes |
| 4A7 | 47381 | 75:9610–96B5 | 71:AFD2, 21 bytes |

The final 4A6 region begins exactly at the high marker boundary. Its 699 bytes including separator exceed the earlier 616-byte candidate. The earlier 75:BE80–C0E7 space stays untouched. The three directory slots are the only other edits besides checksums. Mesen compares all 3,072 selector entries and 74,184 reader paths. The full English recordings reach all 220 new marks.

## What the controller proved

The ten pairs cover 18,117 samples per image and 36 panels checked against the expected Bold ink. Two recordings on each cartridge start at Julian’s ordinary cave checkpoint at 140,864 without any edits to memory.

* The first walk reaches Monika at 143,213. She calls the player by name. Steam omits the SFC’s separate thank-you. The English recording holds the page describing Godwin while the original receives one more A at 143,570–572. Recruitment through B39, B3A and B3B begins at 143,759 on both. Field control returns at 143,771 with character 6 in the second party slot, F485 at A0 and the player name intact.
* The second walk takes the other fork, passes the enemies, reaches the flame in map 135 and enters combat. All traces including per-frame WRAM match on that route. The gallery includes the unmodified weapon selection at 145,800. The tape and starting state allow that battle to be tested separately.

Four additional recordings change only the stored name near Monika. Stock Julian and typed Julian render identically. I, Luna and eight Ws fit the same first line with the exclamation mark. The original temporary member-name lookup and retired script cursor are checked separately.

## Isolated Godwin dialogue

The remaining four tests use the reached state on map 135 at 145,433. Its full WRAM hash must match the natural approach. The fixture moves the flame from x184 to x216 in DA2A to isolate the dialogue. The ROM leaves the fight intact. The controller then steers to Godwin, reaching 4A5 at 145,803. The Julian test changes nothing else. The alternate tests set the role and companion guards in F482 and F485 and Monika’s lead ID and name where needed. They retain the Julian sprite and do not assemble a second party member. They validate the branching dialogue, without claiming a full battle victory or a walk from Monika’s opening.

Solo paths return on 146,520 for Julian and 147,420 for Monika. Both paired paths enter 4AB. Julian enters at 146,343 on both. Monika’s last English page needs four more draw frames and reaches the shared wait at 147,248 instead of 147,244. The verifier pins the four specific 4A6 addresses opposite the original 43:6D76 wait. The next input is unchanged. Every sampled step compares position, party and inventory hash, active state, random cursor, funds and clock. The assisted paired runs end partway through 4AB, after the first handoff.

For spacing polish, retain the normal gap after Julian’s name. The second rescue page uses three rows with 114, 121 and 65 pixels of advance in a 128-pixel field. The longer appeal to Godwin uses the original four-row box. Keep “father, Frantz?” together and preserve the no-space ellipsis in “rumors...they”. Steam splits the final line across “reconciliation” and “between”. Both pages fit at the normal font size.

## Repeat

With the prior cave checkpoint available, run `python3 -B -m unittest discover -s tests -p test_larkspur_rescue.py`. The exact movement tapes are available as `u.approach(True)` for the meeting and `u.approach(False)` for the flame. The recordings check the stock approach against the saved states before exercising the assisted paths.

```python
from tools import larkspur_rescue_check as c
root = c.s.ROOT/'repeat'
base = c.b.read()
c.u.paired(root,base,c.s.build(base))
c.probes(root,record=True)
print(c.verify(root))
with (root/'index.html').open('x') as report:
    report.write(c.gallery(root))
```

For a joined cartridge call `c.u.record(folder,cart)` then `c.joined(folder,cart,digest)`. The ordinary battle control still expects the earlier Broadsword panel. A later weapon label layer will require its own comparison.
