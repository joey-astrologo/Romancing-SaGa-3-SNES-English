# The Traveling Myules

[Controller comparison](../work/loanne-west/evidence/index.html) · [Recorded measurements](../work/loanne-west/evidence/results.json)

Katarina can leave Loanne after [the gate refusal](loanne-gate.md), take the world map cursor west and enter Myules. The northwestern door beside the PUB / INN sign leads to the bartender. Asking for information reveals a lead on the stolen Masquerade. This private experiment starts from Dogwood `ab737b80`.

## Five Steam lines

| Event | Steam line | Text |
| --- | --- | --- |
| 4CD | 58254 | Welcome to the Traveling Myules. |
| 4CD | 58257 | Anything to report? |
| 4CD | 58259 | Part with ally. |
| 4CD | 58261 | Banter. |
| 4D1 | 58338 | There was an unusual fella not from here who took a boat to Pidona. That short sword he had with him was somethin' else! |

The town and destination are literal words in Steam. There is no live name token. The clue fits in the existing wide window with four rows and a single advance. All 2,762 foreground pixels agree with the Bold font. The menu has 1,845 ink pixels. Its highlight moves across the three rows with 502, 344 and 183 selected pixels respectively.

The Japanese greeting and three choices at FB:48BE occur together in twelve events. The Myules-specific choice targets and tail identify 4CD uniquely. The clue begins at FB:4994. Its second character 派 is encoded as 22 B0 in the original screenshot and script. The original wraps automatically after 男が and waits at the event limit. The source comparison handles these controls locally.

The other copies in 037, 0F4, 49A, 501, 59C, 5C8, 5ED, 664, 6F6, 6FB and 711 keep their scripts and directory entries. Other towns use different Steam greetings and information prompts for the same Japanese words. The study changes no global pub options, employment, trading or party handlers. These other towns were checked statically. Only the Myules bartender was reached with a controller here.

## Controller evidence

Two independent Snes9x power-on runs reproduce the previous 18,940-sample gate route. The player selects Myules at 19,110, enters town at 19,169, enters the tavern at 19,617 and speaks to the bartender at 19,930. The same controller movie visits all three choices before ending at 21,240. The menu is ready on the original frames 19,972, 20,442 and 20,842. Four extra dispatches in the greeting balance four fewer dispatches in the options.

| Choice | Original flow retained |
| --- | --- |
| Information | 4CE at 20,108 then the Pidona clue in 4D1 at 20,109 |
| Part with ally | 4CF then B30. Katarina is solo, so the game says there is no companion. |
| Banter | B33 calls BE0, returns to 4CD and calls B34. Both callers resume on the expected bytes. |

Every sampled event number, map, player position, activity, call depth, RNG value, party digest, player name and button agrees. Script positions and whole-WRAM digests differ after translation. The nine screenshots outside the greeting, choices and clue agree byte for byte. Party removal with actual companions remains untested. B30, B33, B34 and the generic information reply remain in Japanese.

## Input timing

Both images produce the same checkpoint before the first talk. Twenty-six matched single-frame presses sample every tick from 20,146 through 20,171. In Japanese the clue reaches its limit at 20,147 and accepts a press starting at 20,150. In English it reaches the limit at 20,159 and accepts a press starting at 20,162. **The extra 12 frames of drawing take about 0.2 seconds.** A one-frame tap from 20,150 through 20,161 advances Japanese and leaves English open. Each version begins accepting A three frames after reaching its wait. After an accepted press both return control five ticks later. The cold movie uses 20,315 on both images.

Two additional pairs resume at the same checkpoint. Pressing B at the choice gives the original banter path. An assisted test clears the low nibble of 7E:F4BD for one dispatch at FB:48FD and restores it on the next frame. This reaches 8B9 instead of 4D1 and reproduces the Japanese fallback and dismissal. The latter fixture is a branch test, separate from the cold Katarina run.

## Cartridge guards

The standalone SHA-256 is `5fc54fa552cbec53d26af311fb00141734a51ca5111f601e2257d290cbc4d71a`. Only slots 4CD and 4D1, 53:6550–66C4, marker bytes 54:0CAB–0CD8 and checksums change. The original mirror and expanded copy from 53:6426 through 67FF must match before insertion. The region follows the separate companion experiment's 53:6546 end and precedes the protected palace script at 53:6800. The companion experiment is absent from the parent.

**Keep 53:66C4 zero.** The clue ends at this exclusive limit. The renderer reads one byte ahead to tell whether its last compressed text block continues. With the old A0 byte here a diagnostic run advanced the cursor to 53:66C6 and corrupted the map. A zero after the last block prevents the overrun and retains the native event-limit wait. An explicit second wait would require another press. Tests pin the zero and reject a trace that steps past the limit.

Mesen checks 3,072 directory entries and 229,379 marker samples. The 69 new markers raise bank 53 to 1,901. Bank 55 remains at 391.

```sh
python3 -B - <<'PY'
from tools import myules_pub as pub
base = pub.SOURCE.read_bytes()
trial = pub.build(base)
root = pub.ROOT / "repeat"
pub.record(root, base, trial)
print(pub.write(root))
PY
python3 -B -m unittest discover -s tests -p test_myules_pub.py
```
