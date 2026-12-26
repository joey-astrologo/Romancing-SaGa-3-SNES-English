# Delphinium · Travel plans

[Before and after](../work/delphinium/index.html) · [Verification](../work/delphinium/verified.json)

Private 8 MiB ExHiROM based on Carnation. The IPS takes an unheadered Japanese v1.1 ROM. Hardware tests are deferred.

| File | SHA-256 |
| --- | --- |
| [ROM](../build/latest-build/RS3-English-Delphinium-ExHiROM.sfc) | 2988228b8a11c2ab26e56eff42a0525f9787887de41b68b85b8bd99eee0086f5 |
| [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Delphinium-ExHiROM.ips) | 322f36226163262709c119b011ec439f552f2164d389e51a11d5b0eb80d2d4c3 |

## Loanne

[Khalid’s invitation](larkspur-lance.md) adds 485 and 486. The combined cartridge reproduces 15 routes with 105 captures. A manual pause follows “Definitely!” Acceptance adds both sisters. Declining and backing up leave them in the pub.

[Crossed travel plans](larkspur-cross.md) adds 46A, 473, 47F and 480. Twenty-one visits with 161 captures include the live name Luna and assisted name variations. Thomas speaks to Khalid in 473. In English his line no longer calls the Japanese sentence ending B8B. The ten pauses cover the same two speakers with one page reassigned per Steam. Omit the three records without words from the coverage figure.

## Pidona and Yarmouth

[Pidona](../work/delphinium/2988228b/pub/index.html) adds 500 and 501. Thirteen panels include the bartender’s choices and the assisted Maximus clue. The original B shortcut selects Banter. The reply to the request for news uses a separate script.

[Yarmouth](../work/delphinium/2988228b/yarmouth/index.html) adds 624–627. The paired route starts at power-on. Return to the house after the rescue, walk to the child and see the reply at 40,554 before the first A press at 40,619. Both traders have controller routes. The later excuse and the check with Lance already known each use a one-byte setup on that walk. The English uses the Steam page break. Three extra delay commands preserve the map reveal on 41,460. The final 32 changed pixels are in the fire and match Carnation at 41,937. The party, position and release at 41,762 agree.

## Reproduction

Run `python3 -B -m tools.delphinium_stage` to check the four overlays, rebuild the IPS, verify its round trip and check the retained emulator traces. Run `python3 -B -m tools.delphinium_report` to regenerate the visual report. The scripts use the supplied local game files. For new recordings choose fresh output paths for the three routines in `tools.delphinium` and regenerate the two town galleries before verification.
