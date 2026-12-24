# Native data protected in Rowan

Rowan `8f3339f3…` and the original half of the expanded test image pass the [static audit](../tools/rowan_audit.py). It compares the guarded bytes against the Japanese Rev 1 cartridge before reading the tables. The earlier [sprite audit](sprite-streams.md) separately checks all 256 records in the E2 and E3 battle sprite directory, including the two approved popup replacements.

Addresses below are SNES addresses with inclusive ends unless stated otherwise. The [integrated relocation](../tools/rowan_tables.py) and [wallet moves](wallet-english.md) restore the stock bytes. The findings describe specific readers. They do not establish that every remaining bank gap is free.

## Battle lookups

| Native data | Reader and bound | Earlier conflict |
| --- | --- | --- |
| FE:3800–39A4 | C5:46C5 performs 16 category scans. The last count at FE:38D0 is D4, yielding 224 distinct keys overall. | Wallet code at FE:38D7–3918 introduced false skill matches. The shorter C2:24AC action grouping alone missed this. |
| FE:394B–39AD | C2:A89B reads pairs until the FF key. | The sentinel remains intact. |
| FE:3A4B–3C64 | C2:A75A skips two header bytes and twice the count for each of 66 rows. | The next byte FE:3C65 was the start of skill data. The scanner has no explicit sentinel. Four flagged action IDs without a key, 6D, 81, A6 and A9, are stock みてい placeholders with no help. Rowan preserves the entire following gap as well. |
| FE:3D4B–3E4A | C2:AAC4 indexes by the action byte. The flag and field tests at C2:AA14 admit 48 candidates, starting at ID 1D. | Earlier skill storage reached 3D6C. In particular 3D68 became D1 for ID 1D. Wallet code also used 3E07–3E4A. Protect all 256 entries even where those tests have no candidate. |
| FE:3E4B–3E98 | C2:4FDB scans nine more counted rows. | Preserve the first FF after the rows as well. |
| FE:670B–675C | C2:F20A takes five-byte steps over 16 records before comparing the next **word** to FFFF. | A wallet fragment beginning at 675C overwrote the high byte. |
| FE:7F5B–8C39 | C2:0731 reads 256 increasing 16-bit encounter offsets. The last record starts at FE:8C32. Its type is 00. After the six-byte header C2:0A97 reads two bytes and C2:17E6 uses the copied field. | The final record ends just before skill storage at FE:8C3A. |
| FE:915B–919B | C2:0A1A reads seven non-FF selectors. C2:F346 and following routines access offsets 0 through 8 from each eight-byte stride. The largest selector is 7. | Skill storage overlapped 915B–915D and 9194–919B. Both ranges are restored. |
| FE:94C3–95C2 | C5:42A1 checks all 256 possible skill IDs. FF means no description. | The wallet strip at FE:9598–95C0 replaced empty entries for D5–FD. |
| FE:9FB2–9FB7 | FE:ED55 scans until a match or FF. | The Lobo routine occupied the FF at 9FB7, adding bytes of executable code to the list. |

## Live list search

The [zero-award probe](../tests/mesen/wallet_relay.lua) uses the [wallet checkpoint](wallet-rowan.md). All four native lookups occur after the no-payment exit. [Hazel](../work/rowan-audit/terminator/control/lookup.tsv) reads 99 table bytes, including code, while [Rowan](../work/rowan-audit/terminator/trial/lookup.tsv) reads 24. The search keys in order are 11, 5E, 00 and 05. Three Hazel searches ended at FE:9FCD. Key 00 instead matched an operand at FE:9FC0. Rowan stops on FE:9FB7 for all four. No persistent inventory or wallet change was found in these snapshots. Timing details are in [the payment comparison](wallet-english.md).

## Tilemaps and animations

C3:6E31 transfers 32 KiB from EE:0000 into VRAM. C3:6DFF transfers EE:8000–9FFF. C3:6FC4 indexes the 30 offsets at EF:C756. C3:7061 reads a map selector from EF:C05F plus that offset. C3:72BA uses the F9:B000 directory relative to F9:B018. C3:244A expands two byte planes per map. All eleven map records expand to exactly 1,024 cells each, ending before F9:D69D.

Scenarios 0A and 1C both select map 4 at F9:BDC7–C152. It contains 28 references to tiles 1D0–1D3, 1E0–1E3, 32C–32D and 33C–33D. The earlier Spit Venom strips occupied EE:3A00–3A7F and 3C00–3C7F. Feint occupied EE:6580–65BF and 6780–67BF. All 28 cells fall before row replacements beginning at byte offset 0640. This is a static usage count. We did not play the two mass battles to determine the visible effect. The other two affected areas, EE:3700–3782 and 37E2–3809, have no references in those eleven maps. Rowan restores them too.

C3:8146 and C3:8219 produce transfer descriptors from the 40 offsets at EF:CBB1 and frame metadata at EF:CC01. C3:F300 schedules 128 bytes per frame for the first 30 entries and 512 thereafter. The 157 frame slots stay in EE:A000–DFFF. The guard covers all 57,344 bytes at EE:0000–DFFF.

## Additional asset boundaries

* FE:ACD6 reads the Japanese font in EC. FE:A841 and FE:ABCB read the smaller glyph tiles at FE:F000. The audit preserves all of EC and FE:F000–FC5F, including the adjoining palette. C0:0AD7 reads FF:D90B tiles and C0:0AB7 loads eight palette bytes from FF:E00B–E012. That last read ends immediately before the FF:E013 English allocation.
* C1:108B locates 320 layouts using E6:E580. C1:1339 selects a primary record from E6:FA00. C1:1378 adds layers via E6:FD00. C1:1400 expands exactly 32 bytes per tile. The 115 primary and 120 secondary streams account for 12,543 tiles. Last records in each bank end immediately before E4:FF32, E5:FCDD, E6:936F and E7:FDE0. Each is a safe boundary for that reader.
* FF:0E53 reads 64 pointers at F7:0000. FF:0E90 checks 00 FF FF at each end. F7:FFD6 is both the last FF of a terminator and the first byte of a wallet strip. It remains FF in the combined cartridge. The guard checks this byte explicitly. The other bank ends are F6:FFFC, F5:FFE7 and E1:A937.
* C6:066A and C6:0515 use two audio transfer directories. All 174 length-prefixed records are contiguous when sorted by address. C6:059A loops while the remaining signed count is nonnegative after copying three bytes, so the last read includes CC:E9BB, one byte past the final declared payload. The guard includes that extra byte. The first changed byte of the adjacent allocation is CC:E9BC.

## Recheck

```sh
python3 -B -m unittest tests.test_rowan_audit
python3 -B - <<'PY'
from tools import regression as r, rowan_audit, rowan_wallet_relay as wallet
base=(r.WORK/"hazel2/test.sfc").read_bytes()
image=(r.WORK/"rowan4/test.sfc").read_bytes()
print(rowan_audit.audit(image))
# To capture again, use a fresh directory and pass capture=True.
print(wallet.lookup(r.WORK/"rowan-audit/terminator",base,image))
PY
```
