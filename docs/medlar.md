# Medlar · The Grail and the forest

[Compare 16 pairs](../work/medlar/index.html#scenes) · [Checks](../work/medlar/verified.json) · [Tests](../work/medlar/tests.log)

Two events with earlier English passages still had Japanese in the middle. Medlar restores Steam 46151 and 47110. The laugh in 46173 was already English. Both corrected events count once in the script total.

## Two questions for Leonid

Mesen starts event 4E3 in an assisted room, selecting the question via 4E5 or 4E5 and 4E4. The reader now waits after “You are not mistaken,” before appending the remainder of the sentence. The warning gets a fresh page. Both variants exit 32 frames later with the same 256 bytes of quest flags as Persimmon. The test checks the original upper question, the English lower lines and the laugh. The selector for 4E3 now points at 61:3FB0–4110 including the terminator. Keep the previous copy at 42:7E3D reserved.

## Monika’s moving window

Snes9x replays Julian from a saved checkpoint and Monika with an assisted role change. At 75:772E–7734 the forest script calls the previously empty 978 at 61:4118–4122. The shorter wait offsets the extra drawing time. The helper identifier remains in memory for 190 frames. Script position converges after seven frames. The original 4A1 and 4A0 transitions, player data and movement match over 8,587 paired samples. The check excludes the full RAM hash because the lettering and helper state change. Three captures on each route check every visible white pixel, including the window moving off the bottom. The frames before, after and at the end of both clips match.

## Scan of the installed field scripts

[Field inventory](../tools/field_inventory.py) runs the real dispatch up to the drawing decision in a temporary Mesen harness. It tests all 69,434 possible marker addresses in 1,250 selected field scripts. Decoding the commands accounts for 67,631 Bold markers. The original range checks would also match one operand and three fillers if entered there. The scan skips four [automatic prologue panels](oxalis.md), padding and known islands behind unconditional jumps. It does not cover every native event or prove reachability.

The remaining ten events are unchanged. Review 469 and 472 with the camp variants, 48E, 490 and 492 with the travel options, 4B1 with the ellipsis, and 553 and B32 with alternate speakers. 4F6 retains the approved native price column. Three punctuation marks in 852 have a separate [name renderer](juniper-names.md). Check the fallback branches before crediting any further lines.
