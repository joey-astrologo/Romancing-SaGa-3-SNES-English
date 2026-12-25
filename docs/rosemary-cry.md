# Myules inn · Show of Wonders

[Window comparison](../work/tarragon/cry/reading/index.html) · [With the party list](../work/tarragon/cry/with-party/index.html) · [Tatyana](../work/tarragon-party/paired/index.html) · [Tests](../tests/test_rosemary_cry.py)

These are private Tarragon studies. The verified Rosemary cartridge is unchanged. Both layouts use the five Steam records 18480, 18500, 18520, 18536 and 18538. A clears the question to show the choices. B keeps it visible in the wider native window. Both use the Bold font and retain the extra pause in the female reply. The approved layout is B alongside the centered “No way!” reply at the pub.

## Source and routing

The Japanese text matches event 8F9 after expanding the two speaker suffixes and accounting for one contraction. The game reads 41 01 4B 00 as a single command. The transfer replaces the following 4F 24 at FC:55B4. It checks the bank, address, limit, event and nesting depth. Ordinary visits still take the original exit before reaching the transfer.

The Japanese script calls BC1 and BB6 for suffixes. The English version uses the same actor condition to choose whole sentences in 8F9. The last event ID in memory consequently differs. The tests check these two exact sequences. The event directory stays unchanged. Each layout passes 1,632 Mesen transfer cases, 3,072 directory lookups and 229,379 marker routing samples.

## Gameplay checks

For each layout a Snes9x run from reset and five checkpoint variations cover the normal stay, one aurum, two insufficient-funds replies, leaving and cancelling. All 65 images, logs, checkpoints and memory files agree with Rosemary. The quest tests temporarily set two flags just before the check and use a temporary actor ID for the male reply. They do not establish an unassisted route to the quest.

The four assisted paths per layout reach all 85 text markers and validate all 18 pictures of text against the exact Bold pixels, including both highlights. Going to investigate reaches map 1FA with flags 01 F0. Staying reaches map 062 with flags 00 00. The comparison covers movement, random state and the full 1,280-byte party and story block at three samples. The female reply uses one additional A press in this replay. Waiting an extra 150 ticks on the Japanese page brings both clocks into alignment. Without that wait only F30C and F30D differ in the final party block.

The first pair of trials builds on the [pub changes](../work/tarragon/pub/index.html). The second pair adds the party menu and Tatyana’s centered refusal before the inn change. Reversing the order of the inn and party edits produces identical cartridges. Run `python3 -B -m unittest tests.test_rosemary_cry` to recheck both pairs with the private captures. For fresh recordings use `tools.rosemary_cry_check.record` with an unused folder, then `verify` and `gallery`. The party pair uses `base=tools.rosemary_pub_party.build(tools.rosemary_pub_party.parent())` and the matching `reference=tools.rosemary_pub_check.ROOT` when verifying.
