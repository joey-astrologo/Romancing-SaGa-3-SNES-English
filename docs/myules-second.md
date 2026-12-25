# Tatyana catches up again

[Second encounter gallery](../work/myules-second/evidence/index.html) · [Timing and routing](../work/myules-second/evidence/results.json)

The independent trial starts on Dogwood `ab737b80`. The player takes Katarina west to Myules and down the steps from the pub. The girl catches her three times on this route. Only the second encounter changes here. The first encounter and the tavern have separate trials.

## What the player sees

Tatyana says “But I caught you!” in event 8CE, Steam 17833. The speaker check calls 8D6 and branches to the original reply event. Sarah and Monika share Japanese text in 8D6. Ellen and Katarina share Japanese text in 8D7. Within each shared script a local check of the original A9 flag selects the appropriate Steam variant. All seven Steam records match the original Japanese. The Julian match uses DD for べ in 遊べよ.

| A9 | Speaker | Event | Steam | Reply wait, Japanese / English |
| --- | --- | --- | --- | --- |
| 0 | Julian | 8D8 | 18051 | 19,926 / 19,929 |
| 1 | Thomas | 8D9 | 18054 | 19,939 / 19,939 |
| 2 | Mikhail | 8DA | 18061 | 19,935 / 19,935 |
| 3 | Khalid | 8DB | 18064 | 19,936 / 19,936 |
| 4 | Sarah | 8D6 | 18027 | 19,936 / 19,936 |
| 5 | Ellen | 8D7 | 18039 | 19,932 / 19,932 |
| 6 | Katarina | 8D7 | 18039 | 19,932 / 19,932 |
| 7 | Monika | 8D6 | 18027 | 19,936 / 19,936 |

The cold Snes9x controller run samples 20,220 frames. It reuses the first-contact route and continues with A at 19,910 and 20,050. Eight assisted replay pairs resume at 19,812 and temporarily change only the speaker nibble of 7E:F4BE from 19,814 through 19,964. Katarina remains the visible player character. The prior Dogwood cold creation recordings in `work/dogwood/gate/camp/{sarah,ellen,monika}/Luna/states.z` confirm speaker values 4, 5 and 7 in the party records. The unchanged Katarina route gives 6.

Both versions wait on Tatyana's line at 19,833. The standard inputs produce the same player position, event number, activity, party data and RNG on every sample. Checks cover the nested dispatches, all visible foreground pixels, the window close and the next event. The full memory digest differs while running the translated script. The third encounter reaches 8BE again at 20,135, passes through 8CE at 20,138 and enters 8CF at 20,139. The screenshot at 20,220 remains Japanese and matches the control.

Julian’s “Kid, find somewhere else to play.” takes twelve text steps. The first row wraps automatically after the ninth cell. The original has nine steps, so the nested call returns three frames later. Eleven assisted pairs test A on each frame from 19,925 through 19,935. **Single presses at 19,929–19,931 advance Japanese while English is still waiting for input to become available.** The first accepted frame is three ticks after the wait begins in either language. From 19,932 the same presses advance both and produce the same exit screenshot.

## Guards and reproduction

The trial SHA-256 is `baa7c3f37736669ee085c6711457e96a523caa92e5aad9af9c6ddd1355214431`. The seven scripts and their trailing zero bytes occupy 53:5A00–5C95. All 100 new markers fit in 54:0B40–0B8E. The directory slots, payload and markers are separate from the first contact. The original mirror and expanded bytes are checked through 53:5CBF. Mesen verifies all 3,072 selectors and 229,379 dispatch probes, including 1,932 active markers in bank 53.

```sh
python3 -B - <<'PY'
from tools import myules_second as second
base = second.SOURCE.read_bytes()
root = second.ROOT / "repeat"
second.record(root, base, second.build(base))
print(second.write(root))
PY
python3 -B -m unittest discover -s tests -p test_myules_second.py
```
