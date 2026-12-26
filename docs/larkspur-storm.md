# Reunion after the cargo scene

[Paired Snes9x captures](../work/larkspur-storm/4b1b8bd5/index.html) · [Script assembly](../tools/larkspur_storm.py) · [Controller tapes](../tools/larkspur_storm_run.py) · [Checks](../tools/larkspur_storm_check.py)

This private layer adds five provisional Steam records on top of [Guardian](larkspur-guardian.md) c470f25f. Its SHA-256 is `4b1b8bd539fb571d89f79568e4931aab69e454670288b8a3ac4632148e4403ea`. Both slots were empty. The Japanese scripts, SFC speaker and companion commands, and Steam text are checked locally.

| Lead | Event | Steam records | Bank 73, end exclusive | Final wait | Back in control |
| --- | --- | --- | --- | --- | --- |
| Julian | 4BF | 48491, 48496, 48503 | 2D70–2E70 | 159,548 | 159,916 |
| Monika | 4BE | 48463, 48473 | 3048–3229 | 168,063 | 168,431 |

Julian walks from his earlier controller-only capture after 4BA through the staircase and returns to the captain’s cabin. Monika uses the prior cave role and flame fixture. She advances the aligned farewell at 159,594, speaks to Julian, witnesses the cargo scene, goes downstairs and speaks to him again. The cabin and lower-deck encounters both lead through B39, B3A and B3B, add the correct companion and allow a further 16-pixel walk. No battle outcome is part of this check.

The first warning stays visible while the original rumble runs for 130 samples and the remainder appears. On the two default routes, the rumble starts 1 and 5 ticks later, respectively. The final manual pause opens 11 and 22 ticks later. English remains on screen until the player advances. An earlier tap during drawing can arrive before that pause starts. The tests advance 503 ticks after talking on both versions, with B on the short I cases and A on the others. No new wait, effect or party command was added.

For polish, the lower window on Julian’s route uses the 14-cell preset while the upper window stays narrow. The first sentence uses 216 of 224 pixels and automatically wraps at the end. Monika’s longest first line with eight Ws measures 186 pixels. The second line resumes at x160 after the ship effect, leaving a 9-pixel advance gap between the sentences. A separate line would spill a fifth row. Keep the native text split for now.

The ten pairs test both stock leads and four name substitutions each, limited to the eight name bytes immediately before talking. Typed defaults match stock, and all 20 English panels match the expected Bold pixels. Across 9,876 paired frames the same controllers produce the same script sequence, activity, coordinates, RNG pointer, party block including clock, and money. The name stack, text buffers and script pointers naturally change. Every post-join picture agrees. The 97 new glyph positions all execute. The Mesen check covers 147,912 marker decisions, 3,072 selectors, 1,603 bank 73 marks and 7,069 previous-bank marks.

Run `python3 -B -m unittest discover -s tests -p test_larkspur_storm.py` on the retained proof. For new evidence, use a fresh folder with `larkspur_storm_run.record(folder, cart)` and `larkspur_storm_check.joined(folder, cart, digest)`. The independent build uses `s.build(s.parent())` with `tools.larkspur_storm` as `s`. Its control and trial captures go under `control` and `trial`, with `larkspur_pool_run.probe(root/'routing', cart)` on the trial. The Monika approach can be recorded with `larkspur_storm_run.approach()` in a fresh work area.
