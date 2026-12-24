# Moving Thomas’s branch while keeping 5F4 in bank EF

The [Hazel experiment](../tools/hazel_expansion.py) uses the [4 MiB preview](preview-hazel.md) as its control. The new dialogue increases the size of 853. Moving the 114 bytes of event 5F4 to EF:892C frees enough room for 853 and the other scripts in the primary pool. The primary pool now ends at EF:7FE0, leaving 32 bytes. The separate live-name code begins at EF:8C40.

The 8 MiB test moves 46 scripts with 24,441 bytes and 1,592 English markers. The moved 853 occupies 43:7414 through 43:7723. The directory still points at bank EF for 854 and 5F4. The dispatcher must distinguish the two banks even when their cursor values share low words.

## Checks

- Read all 3,072 directory entries, including 53 English hits, and repeat with a full directory. Check 244,226 marker probes including the 39 markers in 854 and nine in 5F4.
- Match 48 scenes against the smaller cartridge. Compare each call, window, item count, slot and page buffer after adjusting only the known addresses. Check field, save and reload in three cores.
- Repeat three name and asset checks in 853. Compare five versions of Julian’s scene, each with 32 pages, and five versions of Thomas’s scene, each with 35 pages. Verify the English glyph addresses as well as the name substitutions.
- Inspect the [recorded results](../work/hazel2/results.json). The experimental image has SHA-256 `bf481a08539a2298e5892d99b5d62584fca4e0054e3799351bd0039fce023f14`. Keep the [physical hardware trial](hardware-spruce.md) separate from this test.
