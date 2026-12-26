# Acacia · Two ports

[Before and after](../work/acacia/index.html) · [Verification](../work/acacia/verified.json)

Private 8 MiB ExHiROM built on Daisy. The IPS expects an unheadered Japanese v1.1 ROM. Hardware validation is deferred.

| File | SHA-256 |
| --- | --- |
| [ROM](../build/latest-build/RS3-English-Acacia-ExHiROM.sfc) | b149916675261a27effa574531b1d1b6f5cc5a5405e70656a6d3add648999c50 |
| [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Acacia-ExHiROM.ips) | 9194e7d9d677e0fda8d2ef05e3e1dfd09ea7379aa58d4ebdbfd29d488ce24cfe |

## Ryblov

[Streets and pub](../work/acacia/b1499166/town/index.html) · [House Rzhyev](../work/acacia/b1499166/family/index.html)

Katarina’s ferry trips from Pidona lead to thirteen conversations and the pub counter. There are 18 Steam records in 15 scripts. The two routes check 73,597 samples per side and 27 English panels. One assisted visit checks that the business flag still leads to the existing Japanese company prompt. The others use controller input. Event 707 has the wider window. Steam’s manual pauses add reading stops to 6FC, 703–705 and 70C. These can shift a flame animation after dismissal. The tests pin those pixels and verify position, funds, party, flags, input and the return to control.

## Trading animals

[The buyer](../work/acacia/index.html#buyer) · [Button timing](../work/acacia/index.html#timing) · [Name regression](../work/acacia/index.html#names)

The ordinary controller route reaches the buyer without animals. The other cases start at the same door with the animal counts or negotiation stage set for testing. The 15 records in 5A6–5A9 and 5AB–5AC include all four offer levels, three sets of choices and the refusal after a fourth request. The game computes the price, checks the sale and pays in its original 5AA script. The live-price reader displays EF01 in Bold. It uses the existing row cursor without allocating RAM. The FD command is limited to the buyer’s bank and area. Preserve the full 75:EF58–F5EF range for these events and 75:F608–F8F7 for the reader.

The 27 paired routes check 92,154 samples, 199 panels and 76 prices. All 15 sale quantities pay the correct amount on the original frame. The fourth refusal ends negotiation without payment and retains the original change to the sold count. A synthetic inverted count checks the zero-price display. A separate 52 pairs exercise one-tick taps. The red selection appears five frames later for the first offer and six later on a counteroffer. In both languages the first highlight accepts Down and B. A accepts a sale one frame later.

The first separate prototype missed default names. A corrected branch and a check on each destination now protect the shared name code. The combined image matches the control in all 386 screenshots and gameplay columns across 93 assisted pairs and 257,128 samples. These include the eight default names, typed copies, varying widths, the guards, and the treasury. Full RAM hashes can differ while drawing text.

## Reproduction

Run `python3 -B -m tools.acacia_stage` to rebuild and verify the private patch in memory. Run `python3 -B -m tools.acacia_report` to regenerate the comparison. Use `python3 -B -m unittest tests.test_acacia` for the focused checks. The experimental [Lily sword code](lily.md) is excluded. Every modified sword region must match Daisy.
