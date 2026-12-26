# Azalea on FXPak Pro

[Private ROM](../build/latest-build/RS3-English-Azalea-ExHiROM.sfc) · [Private IPS](../build/latest-build/RS3-JP-v1.1-to-English-Azalea-ExHiROM.ips) · [Emulator evidence](../work/azalea-staging/41f0348c7d/verified.json) · [Two victories](../work/azalea/paired/index.html)

Use the ROM directly or apply the IPS once to an unheadered Japanese Rev 1 ROM. The patch includes the expanded bank contents. Keep both files private and use a separate save filename.

| File | SHA-256 |
| --- | --- |
| Japanese Rev 1, 4 MiB | `3efa91f18cc6cd012bc213ff421813c113df51e62f68180cc54c782f21616897` |
| Azalea ExHiROM, 8 MiB | `41f0348c7daaf9ccb965db286b0f543cc15425ac01693bf972087b796b1ea197` |
| Expansion IPS | `6fd163e3be6a6fdce9f9a88b6b28e19d36d822a199d9b6b308b07ec29bcc1efe` |

## Optional console check

1. Start Katarina or Khalid using a fresh save. Try a custom name if convenient.
2. At the palace fight, watch the Ogre’s final message. It should include the last attacker’s name. The two smaller enemy labels are still Japanese in Azalea.
3. Check that control returns after the scene. Save, wait for the write to finish, power off and Continue. Compare the party, location, funds and inventory.
4. Record console, route, player name and any unexpected behavior. A photo helps locate display issues.

## Reproduction

With the private inputs and recordings in place, run `python3 -B -m tools.azalea_stage --stage` to verify and export the exact files. Use `--record` only in a fresh evidence directory. The earlier 4 MiB Juniper Events pair remains available. The [trial notes](azalea.md) describe the observed timing and RAM differences. Console validation is pending.
