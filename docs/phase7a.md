# Phase 7A · Blackberry automated audit

[Open the private report](../work/phase7a/index.html) · [Measurements](../work/phase7a/audit.json) · [Tests](../work/phase7a/tests.log) · [Dashboard checks](../work/phase7a/dashboard.log)

The owner approved the automated audit on December 27. Blackberry remains the private playtest build. The owner plans a full run separately. Keep the Steam text extremely faithful. Log any spelling or small, unambiguous corrections with both readings for later review. No game text, timing, graphics, ROM or IPS changed in this audit.

## Results and limits

* The staged IPS reproduces the 8 MiB ROM. The original choice inventory covers 556 entries. The structural scan checked 3,900 skips and 2,147 two-way tests. Three skips deliberately share their last byte with another command. Their exact sequences are guarded. This does not prove each possible sequence of choices.
* The field reader accepted 68,201 command markers and another 312 in six speaker scripts. Thirty-five empty markers are limited to three early scripts. The lettering pass checks fixed glyph codes, repeated letters at tile seams, maximum continuous run and the order of repeated template blocks. It records 144 offset starts for polish, including centered text. It cannot model every window size, line advance or interleaved drawing command.
* There are 235 live templates. The audit checked five values on 168 name rows, 255 item names on all 24 item rows and digit boundaries on 43 number rows. It measured 7,381 renderings of the Bold foreground. One stress case reaches the last column, recorded in the [spacing log](spacing-review.md). An additional 306 native substitution instructions use other mechanisms. The template counts exclude them.
* The original glyph scan still has 11 scripts with native codes. Existing tests cover the alternate paths and initials in 469, 472, 490, 492, 4B1 and 553, the [dormant invitation](loquat.md) in 48E, [pub routing](damson.md) for B32, fare digits and punctuation in 4F6, punctuation in 852 and binary digits in BFB. See [the branch verifier](../tools/field_branches.py). Original Japanese data can remain behind a branch. A raw byte search cannot establish visibility.
* The current menu check follows both the old and relocated star reader. The map fix moved the 1,120 bytes by one and restored a terminator. The audit checks the actual pointer, terminator and masks. It covers 185 help slots, the 145 paged descriptions, compiled formation help, objectives and menu labels. The 765-row source table covers the reference labels only. The four innate skills have their own installation check.
* The battle and army checks cover 70 directory slots, eight catalogues and 153 active army messages. The twelve compiled business, map, tutorial, credit and related layers still match at all 96,909 final addresses. These checks detect changed known assets. They cannot discover a previously unidentified image. The [ending evidence](../work/blackberry/ending/index.html) is from earlier Mesen runs on this same hash.

## How to read the Steam comparison

The audit reconstructs the ledger, preserves grouped credits, consults Japanese byte matches and searches the installed text in storage order. It ignores whitespace and pauses while retaining spelling, punctuation and case. Related scripts can share an ending or supply a portion of one line. A direct reference can be a branch destination. Search results do not prove speaker assignment, word spacing, reachability or page order.

All 3,022 records are indexed. The 1,930 single-script hits, 337 grouped hits, 119 called-script hits, eight joined passages and three [logged corrections](editorial.md) account for 2,397 records. The remaining 625 include 178 branch-tagged records and 447 substitution records. The first scene review queue has 126 with one or more unmatched fragments and eight with no fixed words. No fixed-only passage was left without an explanation. Inspect the queued excerpts with their original scene evidence before changing anything. A placeholder can replace several neighboring letters. The 507 IDs with shared wording and 168 rows with multiple substring hits overlap other categories. Identical options, small fragments and two versions of the same request are common.

The original source bounds place ship record 48473 in 4BE. This corrects the audit attribution within a grouped release. The wording and ROM already agree. The timed sequence in 5B8 is compared as an ordered group in 7A6. The forest reply shares a letter across 850 and 851. The audit checks the split bytes and the separately rendered enemy name.

## Reproduce locally

Run these commands from the project root with the private archive, release chain and cached observations in place. The report generator reads the existing evidence and writes only the report and measurements on this checkout. It needs no additional output ROM.

```sh
python3 -B -m tools.translation_audit
python3 -B -m unittest -v tests.test_translation_audit tests.test_menu_inventory tests.test_phase4 tests.test_field_progress tests.test_cumin_progress tests.test_blackberry
```

Phase 7A stops with the audit and review queue. Full routes, additional hardware testing, editorial decisions and final sign-off remain separate. Keep the 93% planning estimate until those tasks can be measured.
