# Moss · A voice in the dark

[Paired screenshots](../work/moss/index.html) · [Verification](../work/moss/verified.json)

Private 8 MiB ExHiROM on Acacia. Apply the IPS to the unheadered Japanese v1.1 cartridge. Hardware validation remains deferred.

| File | SHA-256 |
| --- | --- |
| [ROM](../build/latest-build/RS3-English-Moss-ExHiROM.sfc) | dec615fd8fea2e1c872827210485e34c5af8d94964ef2eb048e8a025d5c51a5c |
| [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Moss-ExHiROM.ips) | c0420d93017ae692e2943b992007cb802e747ffb4f51737ec89f555c5ef35f38 |

## Julian and Monika

The [comparison](../work/moss/index.html#alone) begins after Godwin’s rescue and ends in Loanne. Scripts 4AB and 4AC replace the two partial scripts, retaining five earlier Steam records. Scripts 4B0 and 4B1 add the hesitant reply. The four scripts add 43 records. The old bodies remain in the image for compatibility. In the [edited name check](../work/moss/index.html#names), the first letter comes from the live lead. “Luna” gives “L...” before “Luna.” All 26 valid opening letters and five legacy or invalid byte patterns have separate probes. The test checks that the temporary pointer returns to F319.

The twenty assisted routes cover both leads with and without the Minstrel, the stock and retyped names, Luna, I and eight W’s. The 510 room screens use exact Bold pixel comparisons. Character position, party, funds, story flags and return to control agree. Comparing the same final advance, seven name cases change when the Japanese drawing finishes. Three of those cases differ by one tick of the play clock. The only changed court pixels are lamps and the blinking arrow. All final pictures match. Moving only that Japanese advance by the measured drawing difference makes every outcome and court picture agree.

The cumulative build matches the separate English trial across 175,660 gameplay and input samples, 630 screenshots and all 651 memory snapshots outside 14 CPU stack addresses. The separate trial uses the earlier name renderer. Of the 651 snapshots, 251 differ on the stack. The cumulative test also compares the temporary pointer and party data.

## Storage

[Bank 73](larkspur-pool.md) carries 804 text markers. The Mesen sweep checks 147,912 reader cases including all 65,536 positions in each of 73 and 75. Bank 75 retains 6,744 markers. The selector and routing suite covers 3,072 entries and 735,749 marker decisions. These suites overlap. The controller system and 27 reloads remain part of staging.

Run `python3 -B -m tools.moss_stage` to verify the preserved evidence. Run `python3 -B -m tools.moss_report` for the gallery.
