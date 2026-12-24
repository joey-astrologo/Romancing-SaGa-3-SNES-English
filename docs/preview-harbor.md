# Harbor · private English preview

[Open the screenshot gallery](../work/harbor-preview.html) · [Play the ROM](../build/latest-build/RS3-English-Harbor.sfc) · [Get the IPS](../build/latest-build/RS3-JP-v1.1-to-English-Harbor.ips) · [Previous build](preview-relay.md)

Use the ROM directly, or apply the IPS once to a clean, headerless Japanese Rev 1 image. Keep your playtest saves separate. This 4 MiB preview includes Relay and is still a partial translation. Physical SNES and FXPak Pro testing remains open.

## What to try

1. Confirm a character with their default name. [All eight profiles](creation-profile.md) now show the name in English. A custom name stays as entered. The gallery compares the same eight W’s in the fixed cells on the profile and in proportional dialogue. The roster, initial keyboard contents, setup choices and most profile stats still use Japanese.
2. Open **Skills** and inspect an equipped sword, greatsword or axe technique. The build adds 51 names and 59 help lines. Names use the remaster spelling. Help uses shorter wording for the original windows. The [full comparison](../work/tech-list.html) temporarily equips seven lists for testing. The playable cartridge leaves learned and equipped skills alone. Some weapon skills have no description in the SFC data. The selected school heading, unmatched ID 39 and further battle text remain open. See [technique coverage](tech-list.md).
3. In the war camp, watch the small window below the Japanese request. **Podorui?** appears by itself before the reply about goblins and vampires. The [comparison](../work/camp-podorui-review.html) shows the pause and the following wait for A. The place still comes from the live game lookup. [Two more passages](camp-podorui.md) bring the total beyond the pilot to 107 in 52 relocated events.

## What was tested

The [combined run](../work/harbor3/results.json) checks eight default choices, rejecting a choice, a maximum-length name, all seven technique list wraps and a regular forest party opening Spells and Skills. The six party switches retain the English title throughout 102 intermediate frames. The Siren Scream comparison uses an independent 4 WP reference because the previous reader sometimes retained a 9 WP icon and cost under the forced loadout.

Four controller replays cover Mikhail, Julian, Khalid and a delayed input on Julian’s route. Three separate assisted Mesen cases check the name and place lookups. These are targeted tests, with 49 dialogue scenarios, nine Mesen opening checks and 36 libretro cases in the wider suite. The save runs cover Japanese, Relay and Harbor on three cores, mixed names, all three files and a restart in Sinon Woodlands.

The [space experiments](harbor-storage.md) use separate temporary cartridges. The playable ROM uses the existing event directory and uncompressed scripts. Keep the local ROM and patch private.

[Reproduce the tests](regression.md#harbor-preview) · [Project plan](../PLAN.md)

| File | SHA-256 |
| --- | --- |
| ROM | `3790d338298169efe60f4b69c4b82a572440996f9a21f5048aef8703d1fa2c32` |
| IPS | `8669a76d7646df5ebd395e3c8e426597912cff23765d54f884e3fde328cf2995` |
