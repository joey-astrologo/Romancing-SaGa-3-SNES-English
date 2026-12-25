# Sorrel · Loanne and battle trials

[Combined captures](../work/sorrel/guarded/AB/campaign/index.html) · [Measurements](../work/sorrel/guarded/AB/campaign/results.json) · [Story tracker](../work/story-map/sorrel/index.html) · [Scripts still to review](../work/sorrel/audit/index.html)

This private 8 MiB experiment uses SHA-256 `58a8201641b11f562b566b1f313e358411c665eb0195476aa184d5bf4dceff5a`. The first letter of AB selects the [wider battle message](../work/coriander-battle/layout.html). The second selects [clearing the active speaker’s box](../work/chervil-scene/windows.html). Both are provisional. [Chervil](chervil.md) remains the playable trial. [Juniper Events](preview-juniper-events.md) remains the 4 MiB ROM and IPS.

## What changed

- [Khalid and Ellen](../work/sorrel/guarded/AB/ellen/index.html) use eight Steam records in event 481. The walk from the recorded palace checkpoint reaches two additional scripts. The ledger counts 478 Steam entries across 161 scripts. Of 156 scripts visited across the eight openings, 92 contain an English entry. A script can have several branches or control events without any text.
- The [army victory](../work/sorrel/awards/index.html) tests cover Rear March and Swift March with the default commander and edited names. A variable rendering time changed the second battle’s result in an earlier Luna run. The replacement preserves the original outcomes. Nine more order IDs belong to a separate study.
- [Thomas’s battles](../work/sorrel/guarded/AB/battle/index.html) show two Bow notices, SP and Spear/Shortsword. One intermediate SP glyph differs at frame 61109. The comparison covers 137,415 field samples, 13 victories, 148 work RAM samples and 63 CPU snapshots.

## Tests that caught issues

The initial growth trial passed the main route but changed 204 unrelated cases. The revised dispatch checks six actors, six positions and thirteen types of growth. It preserves the previous English result on 18 targets and the original result on the other 450. The comparison uses 2,808 samples per image. Keep the first trial separate as a failure control.

The army renderer leaves 56 bytes of old glyphs in the work area between $0409 and $0457. A separate replay checks the exact old and new values before reconstructing the earlier memory hash. The 87,959 field samples match outside those bytes. The verifier also compares party data, controller inputs, saves and return checkpoints.

The pub tests cover 82 windows across the ordinary walk, a slower reader and seven assisted name cases. The English exchange has two extra pauses. The ordinary route exits on time. Waiting another second at each pause adds two seconds. Inside the pub, 58 background pixels differ briefly in the ordinary recording and 62 in the slower one. The street matches after leaving. The dispatch tests check 6,156 earlier continuations, seven new matches and 38 rejected states.

The Sparkling Mist list test reaches a growth message just as the screen goes blank. A four-way replay isolates the change to the growth renderer. The CPU reaches the original renderer two master clocks later and the end marker eight clocks later. All 54 brightness writes in frames 11980–12006 move within the same blank scanlines by at most 24 master clocks. Values, frames, forced blank flags, battle state and recorded video memory agree. We pin those exact differences. The other 79 brightness files match. A trial that eliminated the horizontal difference changed 324 Snes9x cases and was rejected.

Two Mesen Squall runs returned different buffered video at 34 of 65 points. Each still matches a previous capture at the same frame. The additional references are Chestnut, Dogwood and Thyme. Each reference requires its recorded cartridge hash and 43 exact binary, save and log files. The announcement and command checks remain separate.

## Reproduce privately

With the existing recordings, run the last four commands. The first six require fresh recording folders, the original private inputs and prior controls.

```sh
python3 -B -m tools.sorrel
python3 -B -m tools.sorrel_memory --record
python3 -B -c "from tools import sorrel as s, coriander_growth_probes as p; p.record(s.ROOT/'matrix',s.read('no_growth'),s.LAYOUT)"
python3 -B -m tools.sorrel_spell
python3 -B -m tools.sorrel_guest --record
python3 -B -m tools.sorrel_guest --away
python3 -B -m tools.sorrel_preview
python3 -B -m tools.sorrel_audit
python3 -B -m tools.chervil_progress
python3 -B -m unittest tests.test_sorrel tests.test_coriander_growth_guard
```
