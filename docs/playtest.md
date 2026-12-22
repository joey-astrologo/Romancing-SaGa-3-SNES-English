# Trying the English pilot

Open [RS3-English-Pilot.sfc](../build/latest-build/RS3-English-Pilot.sfc) in your SNES emulator. It already includes both English scenes. Keep your usual ROM and saves separate. The [screenshot gallery](../work/screenshots.html) shows the two scenes under **Both scenes**.

## Fastest way to see English

1. Start a new game. On the gender screen, confirm the top choice, 男, with **A**.
2. Pick **ユリアン** (Julian), the first character with green hair.
3. On the Japanese keyboard, press **Start** to finish with his default name. Confirm the default star and weapon with **A**. Choose **はい** (Yes) on the profile screen.
4. Follow the conversation outside the inn. Press **A** to turn the pages. There are nine English pages, including overlapping windows. After Julian suggests heading inside, the screen fades and clouds appear. The next dialogue is Japanese.

## Reviewing the font

Open the [font review](../work/font-review.html) in a browser. A is the lettering in the playable build. B, C and D are experimental fonts. Use the arrow buttons or the scene list to move between 13 comparisons. **Window** magnifies one dialogue box. **Native 1×** shows the full 256×224 capture. The third button enlarges the full frame as space permits.

Try Julian’s first line for the l and i, Thomas’s three lines for spacing, and both choices for red lettering. The default name uses the English font. The custom name still comes from the Japanese keyboard.

## Two more checks

- To test a player-entered name, choose 女 and pick Sarah (サラ), the first woman. Enter a name with the Japanese keyboard. Her name should reappear on page 7.
- To see the English choice, choose 女 and pick Katarina (カタリナ), the fourth woman. Her opening starts in Japanese. When you can move, walk down the stairs and leave Monika’s room. Finish the conversation in the hall and return through the same door. Wait starts another conversation. Continue preparations lets Katarina stay in the room and save.

The translation currently covers these two events. The menus, name entry, remaining story and battle graphics still use Japanese. Physical SNES and FXPak Pro testing remains open.

## Using the patch separately

[RS3-JP-v1.1-to-English-Pilot.ips](../build/latest-build/RS3-JP-v1.1-to-English-Pilot.ips) is for a clean **headerless Japanese v1.1 (Rev 1)** image, 4,194,304 bytes. Apply it once to a copy of that original if you prefer to create your own SFC file. IPS carries no source fingerprint, so check the original first. A 512-byte copier header would shift every edit.

| File | SHA-256 |
|---|---|
| Clean Japanese Rev 1 | `3efa91f18cc6cd012bc213ff421813c113df51e62f68180cc54c782f21616897` |
| IPS | `c0f5209a84b56382b51b1610123cee4a224a2e4518f8896a5d481c1e1d7e3094` |
| Combined SFC | `af71864dd09aa08542766a5a1f0ca553717c99242dcdf1b2367cd3a25dac164e` |

## Rebuild locally

With the [project inputs](../DEVELOPMENT.md) and WLA-DX installed, run `python3 -m tools.build --latest` from the project directory. This rebuilds the database, compiles the [combined cartridge](combined.md) and checks the IPS against the source before refreshing the two named files under `build/latest-build/`. It preserves other files there, including saves. Ordinary analysis and regression runs leave this directory alone. The [storage](storage.md), [event table](selector.md) and [integrated](integrated.md) experiments use separate temporary images.

Keep the ROM and patch private. Only the local builder and tests belong in the repository.
