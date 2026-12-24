# Relay preview

[ROM](../build/latest-build/RS3-English-Relay.sfc) · [IPS patch](../build/latest-build/RS3-JP-v1.1-to-English-Relay.ips) · [Interactive gallery](../work/relay-preview.html) · [All 42 spells](../work/spell-list.html) · [Verification report](../work/relay1/results.json)

Open **RS3-English-Relay.sfc** directly, or apply the IPS once to a clean, headerless Japanese Rev 1 image. Keep a separate save for playtesting. [Atlas](preview-atlas.md) and earlier builds are still available.

## What to try

1. Choose any protagonist. The [final prompt](creation-labels.md) asks **Are you sure?** Choose **No** to return to selection or **Yes** to continue. Other setup screens, profile stats and default names still use Japanese.
2. After Julian’s first forest fight, press **Select** and choose **Equipment**. Move the cursor between characters. The new character’s title should appear directly in English. The [slow-motion comparison](../work/relay-preview.html#switch) shows the same 17 frames with the old and new drawing routines.
3. Open **Spells** and choose Thomas. His initial list includes Squall. [All six schools](spell-list.md) now have English names and descriptions. The spell names follow the remaster and the help uses shorter wording to fit the original windows. The patch preserves which spells a character knows.
4. At the war camp, watch the [first question addressed to Monika](camp-advance.md). The game still looks up her current name. The same greeting appears on the Julian, Khalid and Mikhail routes.

## Removing the Japanese flash

On Atlas, selecting a different party member uploaded the native title, sex and defense labels before uploading English replacements. The game displayed the intermediate result for two to six captured frames. The fix keeps the first draw at C5:3C06. Only the subsequent switch at C5:3C76 takes a new path.

The [assembly](../asm/direct_panel.asm) checks each party member’s title. The [builder](../tools/direct_panel.py) relocates the original calculations from C5:D209–D66A to E3:F460. It redirects the two string calls to the Atlas English reader and skips the redundant defense labels. The stat and defense numbers still come from the original game calculations. Local return stubs reconnect the existing C5 subroutines without changing their return instructions. The character creation profile does not enter this path. A party with an unknown title retains the Atlas routine and could still show the flash.

The controller replay steps down through all six party members and wraps to Julian. For each of the 102 intermediate frames the title and sex field must match the complete previous or next English header. The twelve labels must stay in place. The verifier checks the settled numbers, icons, selector and party memory against the Atlas routine. It allows the walking sprites and play clock to advance independently. The timing test covers this party and input sequence. Hardware behavior remains unverified.

## Coverage and limits

- The 42 spell comparisons use temporary test lists on Thomas. The test selects each row and wraps to the first spell in each school. The ordinary party replay checks Squall and Sweep. Spell learning, casting, battle announcements and later parties still need separate tests.
- Relay adds the 105th translated passage beyond the pilot. Four Snes9x controller paths, three Mesen name cases and Mikhail’s regular opening replay cover the new greeting. Edited names retain native lettering and punctuation. Earlier limitations such as the later final pause on the following escort request still apply.
- The image stays at 4 MiB. A [capacity check](../tools/relay_build.py) verifies 4,165 bytes across seven script gaps. The largest continuous gap holds 1,536 bytes. Another 1,245 bytes sit directly before the camp script. The current directory has room for 21 more seven-byte entries. Extending an existing event does not require another directory row. Unused bytes elsewhere in the ROM require separate checks before allocation.
- This is a partial private translation. Keep the local ROM and patch private. A physical SNES and FXPak Pro playthrough is still pending.

[Reproduce the tests](regression.md#relay-preview) · [Project plan](../PLAN.md)

| File | SHA-256 |
| --- | --- |
| ROM | `9db767a31d1fd9cfb865872a432fd7a5b6aaea4507a33341729260edc0aed2d8` |
| IPS | `3e02e31f4c7488e114a1ad96002c7b08ab2fbea1d2351f9afe878009a481aaea` |
