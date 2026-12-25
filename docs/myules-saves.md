# Tatyana after power off

[Paired menu captures](../work/myules-saves/index.html) · [Write and read worker](../tools/myules_saves.py) · [Checks](../tools/myules_persistence.py) · [Tests](../tests/test_myules_saves.py)

Katarina catches up with Tatyana in Myules. The SFC selects a dessert alias and puts the new member in the second position. After the party menu appears the replay chooses Save, writes the first slot and closes the emulator. The reader starts a fresh process with only the 8 KiB battery file. It opens Load, returns to the street, opens Party and chooses the second character in Equipment. All three cores keep the file unchanged after loading.

## What the tests compare

* The unassisted Snes9x run picks Souffle. The save matches Hemlock, the translated recruitment trial, the assisted Souffle roll and Redwood byte for byte. Its SHA-256 is `ac5311c5f73ecb3e379065493ef18b7d2071b15ffd1bdd8102032ff63fe80533`.
* For eight additional Snes9x runs the worker chooses a random input byte immediately before the native multiplication at frame 21,457. The SFC performs the calculation and writes the slot. The only different bytes are the check bytes at 2–3 and the ID at 45. The party count is two, with slot 33 through 40 at 7E:F080. The final work RAM capture before opening Party agrees with the [corresponding recruitment replay](../work/hemlock/third/index.html).
* Each roll loads on three cores with and without the English menu change. Each also loads in Snes9x on the original Japanese cartridge, Juniper Events and Hemlock. This gives 72 restarts. The test compares the whole Load and street frames and checks each changed menu pixel against the Bold mask. bsnes 115 blends adjacent high-resolution columns and uses a disk file instead of exposing work RAM.
* The two bsnes cores need more time on the steps. The test extends the three-frame A presses by ten intervals of 150 frames and moves Save by 1,500 frames. The same extended inputs run twice on each of the two recruitment images per core. The four first-run saves supply another 24 restarts. Each bsnes writer supplies the translated recruitment save to three cartridges on three cores, and the Hemlock save to the English menu trial on three cores. This brings the studies to 18 writes and 96 restarts.
* Redwood adds three cold saves, three fresh restarts and 24 imports. These enforce the ten-pixel HP and LP digit spacing as well as each character’s saved alias. The party menu changes are confined to the name and digit rows. [Further high-resolution tests](../work/hemlock-aliases/index.html) include the IDs on each side of the range.

## Limits

The same inputs can reach the girl on different frames, even between Accuracy runs of the same image. At frame 19,776 the [first](../work/myules-saves/extended/third/bsnes2014_accuracy/approach.png) and [repeat](../work/myules-saves/repeat/third/bsnes2014_accuracy/approach.png) differ before the third exchange. On bsnes 115 the two images both chose Candy and saved at the same coordinates. Their check bytes and some map actor bytes differed. The exact cause of that later movement is unresolved. The extended comparison confines variation to the check bytes, alias, time and selected fields in the four 24-byte map actor records beginning at offset 0x7A8. The reloaded player coordinates must agree with the saved coordinates on both readers exposing RAM.

This is an emulator check. The only reported cold restart on a physical cartridge used aligned Rowan. The Skills list can lose category labels after viewing Equipment. See [the earlier control](../work/hemlock-aliases/matrix/roll1/control/1740.png). That issue is tracked separately.

## Recheck

```sh
python3 -B -m unittest discover -s tests -p test_myules_saves.py
python3 -B -c 'from tools import myules_persistence as p; p.gallery()'
```

For fresh evidence use `p.record(p.ROOT / "another-run")` and pass that folder to `p.verify`. Use an unused child directory. The temporary ROM and saves are private to each process.
