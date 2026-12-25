# Sequoia · Tickets, the inn and Skills

[Combined screens](../work/sequoia/combined/index.html) · [Measurements](../work/sequoia/combined/results.json) · [Story tracker](../work/story-map/sequoia/index.html) · [Physical checklist](hardware-sequoia.md)

This private expansion starts from [Redwood](redwood.md). It adds five scripts with 16 nonempty Steam records. The ledger now covers 347 records in 121 scripts. The new controller paths bring the number of visited scripts to 115, with English present in 58. These counts measure different things. The game directory has 2,725 nonempty scripts, including scripts for logic, alternate versions and calls into shared text.

## Known issue

The [direct Formation route](../work/sequoia/combined/formation/normal/trial/1380.png) is English. Entering after Equipment and Skills can leave the [active heading in Japanese](../work/sequoia/combined/skills/equipment/after/2940.png). The two list entries are correct. The original Skills test compared two images with identical Formation code, so it did not detect the fallback. Include both entry paths in the next Formation test.

## What changed

* [Pidona](pidona-port.md) uses the original aligned fare column. The eight prices and separators retain all 1,116 pixels. The additional nine frames of greeting leave the recorded selections intact. All eight exact and one-short balances preserve the original outcomes. Of these voyages, only a paid ticket to Ryblov makes Tatyana leave. The [refusal](pidona-funds.md) and corrected spelling of Vanguard have [editorial notes](editorial.md).
* [Myules](inn-dialogue.md) uses layout B. The units of the guest count and price line up. The two-person recording returns after the third meeting with Tatyana. A separate test overrides the price to 24, then cancels with B. That distinguishes the fields. The [combined recordings](../tools/sequoia.py) cover 130,493 samples across the two towns. This includes checkpoint tests.
* [Skills](redwood-skills.md) restores the lower five category labels on entry. The comparison disables only the repair. A first attempt used Redwood as the control, which also changed the Formation graphics later in the recording. Both versions now use [the two-person Formation list](redwood-formation.md).
* [Peck and Crossbolt](redwood-actions.md) preserve the actor checks and title borders. All six combined camp routes, Khalid's Peck and the palace replay agree with the isolated battle comparison over the repaired menus. The caster matrix repeats the approved ten-pixel threshold and matches Redwood’s ordered brightness changes.

## Timing and controls

The repair transfers 1,728 bytes at frame 14,462. The screen returns on scanline 255 instead of 244 during blanking. The inactive queue retains its length and high address byte. The [second observer](../tests/mesen/sequoia_menu.lua) checks the original drawing log against a shared entry address. The regular and wide Spells tests each record six page transfers at 14,891, 15,011, 15,251, 15,371, 15,611 and 15,731. The compare instruction at 5D:FCB3 receives the length directly. The former observation point at 5D:FCB0 loaded it again. All recorded player data, video memory and sprite samples on those three menu routes agree with the baseline after accounting for the existing wallet layout.

The [forced busy queue](redwood-queue.md) remains a diagnostic. That retry has too little timing margin. The usual repair skips the upload if another job owns the queue. A natural collision has yet to be observed. The special inn 86C, the Maximus diversion, [Pidona street](pidona-street.md), [other party sizes](redwood-formations.md) and [Caldawing](redwood-caldawing.md) remain separate.

## Recheck the private build

Run the following commands from the project folder. The stage command recompiles and verifies the image before accepting or creating the local test file. Keep the standard 4 MiB [Juniper Events pair](preview-juniper-events.md) separate.

```sh
python3 -B -m tools.sequoia_preview --stage
PYTHONPATH=tests python3 -B -m unittest test_sequoia test_inn_party test_inn_dialogue test_pidona_port test_pidona_funds
```

Expected SHA-256 is `4922b7f10b50c5b0bf0e65d78e396dc2ddb394a47a1477ab825941644b8bc074`.
