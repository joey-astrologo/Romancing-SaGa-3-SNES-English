# Basil verification

[Combined report](../work/basil/synced/index.html) · [Measurements](../work/basil/synced/results.json) · [Story tracker](../work/story-map/basil/index.html) · [Hardware checklist](hardware-basil.md)

Basil is a private 8 MiB ExHiROM test. Its SHA-256 is `7207fcf81dca9d0ee08c0ca7975b14c381a9eb5ea42168809e8474e30194d890`. The [builder](../tools/basil.py) checks Saffron A and produces the story image and controls omitting either the journal or battle changes. The two display changes can be applied in either order. [Juniper Events](preview-juniper-events.md) remains the standard 4 MiB ROM and IPS.

## What was reached

The 137,415-frame Snes9x replay starts at power-on with blank SRAM, chooses Thomas and enters Luna. It finishes the inn quest with the Pidona Jewel and 2,620 aurums. All 41 stills in common with Saffron match byte for byte. The two scripts visited at the count’s throne and the route through Sinon illustrate a distinction in the tracker. Of 139 scripts with English, 77 have at least one recorded visit. That includes 4DF, where the standard visit skips the new line. The alternate 4E0 uses an assisted probe and has no recorded controller visit. Eight new Steam text records bring the total to 382. Another 1,445 potential matches require review.

[Grandfather’s assignment](basil-sinon.md) preserves six Steam records and uses the original live substitutions. The SFC scene has 13 stops. The Steam request for a letter adds one. The new controller tape replaces a three-frame A pulse starting at 113339 with two starting at 113323 and 113347. No input code changes. The [combined recording](../work/basil/synced/route/core.json) and five assisted name cases cover all 33 rows. A sixth checkpoint replay confirms the same Luna pages. The comma leaves five pixels before each name. The party receives 1,000 aurums on the same frame as before.

## Two other replies from the count

The [castle compiler](../tools/basil_castle.py) compares records 46063 and 46071 to the Japanese event bytes and Steam English. It keeps the original five conditional transfers at the start of 4DF. The expanded advice fits in three rows. Its Steam pause becomes a line break so the SFC keeps one dismissal. The original place and character lookups in 4E0 still supply Podorui and Leonid. The [reader](../asm/basil_castle.asm) checks the event, limit, return position, length and all five bytes of each name. A final ordinary text block after the live name restores the script bank before termination.

Starting at 75176, four paired checks exercise 4DF, 4E0, 4E1 and 4E2 for 524 frames each. At 75259 the advice probe sets F4AA to 40 hex. The introduction also clears F4C1. The hint uses the existing state and the victory probe sets F4AA to 50 hex. All edits are confined to these emulator tests. Both new replies dismiss on 75365. The blinking arrow differs at 75350. We verify the words there and again at 75359, when the arrow is visible in both versions. Every pixel outside the lettering rectangle then agrees. Both exit captures match.

## Timing and regressions

An initial shared name lookup affected early battles. The new guard follows the previous short path for the tavern. With the added 4DF dispatch the approach to one later fight diverged at 87659. The revised cave hint removes one skip before the first wait. The victory report uses a short hold and two skips before the cue and a longer hold plus a skip before its last confirmation. Some intermediate versions missed the ferry or the inn. The accepted combination preserves player coordinates, party, money, random cursor, map, active event, all 13 victory times and the eventual return to the street. The [verifier](../tools/basil_checks.py) checks each field row, nine altered button samples and 24 full memory samples. The event cursor, interpreter buffers and full memory digests can change.

[Battle actions](basil-actions.md) add Knee Split, two Shadow Weave positions and Feint. The earlier Feint position stays open for [review](../work/basil-actions/feint.html). [Events](basil-menu.md) uses compact row numbers. The wording stays Japanese. One journal session logged extra callbacks after completion. A clean repeat passed the strict check. The eight forest cases and 360 exit pairs match Saffron, including the exact encounter samples. These tests do not guarantee identical random movement in every playthrough.

## Reproduce locally

Use the original game, private Steam database, emulator installations and local recordings. The [staging tool](../tools/basil_preview.py) rebuilds all four images, compares against the captured versions, verifies the evidence and checks the fingerprint before writing the test image. It rejects an existing file with different contents.

```sh
python3 -B -m tools.basil_preview --stage
python3 -B -m unittest tests.test_basil tests.test_basil_castle tests.test_basil_sinon tests.test_basil_actions tests.test_basil_menu tests.test_sequoia_formations tests.test_story_map tests.test_saffron tests.test_saffron_pidona tests.test_saffron_castle
python3 -B -m tools.juniper_journal --preview
```
