# Trying the English pilot

**Use the [Juniper playtest](preview-juniper.md).** Choose Start for the default name or press B on the letter grid to remove one English letter at a time. The blue letter is a preview. The [keyboard guide](creation-delete.md) covers cancelling and re-entry. Keep earlier builds as comparison files. The [Rowan audit](rowan-recovery.md) documents the earlier conflicts with native game data.

The remaining instructions describe the historical four-event pilot.

The historical [pilot](../build/latest-build/RS3-English-Pilot.sfc) included English text in four events. Keep your usual ROM and saves separate. The [screenshot gallery](../work/screenshots.html) shows the original pair under **Both scenes**. [Monika’s ride](../work/monika-ride.html) has its own comparison.

## Fastest way to see English

1. Start a new game. On the gender screen, confirm the top choice, 男, with **A**.
2. Pick **ユリアン** (Julian), the first character with green hair.
3. On the Japanese keyboard, press **Start** to finish with his default name. Confirm the default star and weapon with **A**. Choose **はい** (Yes) on the profile screen.
4. Follow the conversation outside the inn. Press **A** to turn the pages. There are nine English pages, including overlapping windows. After Julian suggests heading inside, the screen fades and clouds appear.
5. Keep watching as Monika rides through the rain. Her three English lines appear and close automatically. In [the Sinon tavern](../work/arrival.html), the innkeeper greets the party and Julian talks about the rain in English. Press **A** after each speech. Next, [Julian asks about Ellen](../work/exchange.html). Press **A** to see Thomas reply “By all means.” above Julian’s question.
6. Thomas [asks Sarah for help](../work/kitchen.html). Advance once to see the question scroll up. Advance again and watch the window follow Thomas as he asks to use the kitchen.
7. On Julian’s route, wait for [the news about the ship](../work/ship.html). Press **A** twice to see Ellen’s replies in the upper window. After “So what?” [Julian’s invitation](../work/tavern-end.html) scrolls into view. Advance through two pages from Julian and three from Ellen. Japanese resumes after “But that's all in the past.”

## Reviewing the font

Open the [font review](../work/font-review.html) in a browser. **D · Bold** is the lettering in the playable build. A shows the original pilot. B and C are alternative designs. Use the arrow buttons or the scene list to move between 13 comparisons. **Window** magnifies one dialogue box. **Native 1×** shows the full 256×224 capture. The third button enlarges the full frame as space permits.

Try Julian’s first line for the l and i, Thomas’s three lines for spacing, and both choices for red lettering. The default name uses the English font. The custom name still comes from the Japanese keyboard.

For a preview of future high-resolution menus, see the left column in the [Mode 5 comparison](../work/high-res-font.html). It uses the selected width. These samples were drawn temporarily in Mesen. The business and name entry menus still use Japanese.

## More checks

- Try an eight-character name for Julian. Ellen should use it with a comma when she says “as friends.”
- Choose Thomas (トーマス) to see Julian use his full name instead of “Tom”. Choose Ellen (エレン) to change the name at the end of the question. Both can use all eight spaces on the Japanese keyboard.
- To test a player-entered name, choose 女 and pick Sarah (サラ), the first woman. Enter a name with the Japanese keyboard. Her name should reappear on page 7 and when Thomas calls her in the tavern. Sarah’s route continues into the kitchen in Japanese.
- To see the English choice, choose 女 and pick Katarina (カタリナ), the fourth woman. Her opening starts in Japanese. When you can move, walk down the stairs and leave Monika’s room. Finish the conversation in the hall and return through the same door. Wait starts another conversation. Continue preparations lets Katarina stay in the room and save.

The translation currently covers the scenes above. The menus, name entry, remaining story and battle graphics still use Japanese. Physical SNES and FXPak Pro testing remains open.

## Using the patch separately

[RS3-JP-v1.1-to-English-Pilot.ips](../build/latest-build/RS3-JP-v1.1-to-English-Pilot.ips) is for a clean **headerless Japanese v1.1 (Rev 1)** image, 4,194,304 bytes. Apply it once to a copy of that original if you prefer to create your own SFC file. IPS carries no source fingerprint, so check the original first. A 512-byte copier header would shift every edit.

| File | SHA-256 |
|---|---|
| Clean Japanese Rev 1 | `3efa91f18cc6cd012bc213ff421813c113df51e62f68180cc54c782f21616897` |
| IPS | `a4d6c2d37b3ed9f59d2534f1e26a6ad91d7adf32f01dba7d8256f9de99b21b23` |
| Combined SFC | `8c19c71205e0f06b80fdfa044c84a2c91cf38f2db03f6c9392c748d7c43bba73` |

## Rebuild locally

With the [project inputs](../DEVELOPMENT.md) and WLA-DX installed, run `python3 -m tools.build --latest` from the project directory. This rebuilds the database, compiles the [four-event cartridge](tavern-end.md) and checks the IPS against the source before refreshing the two named files under `build/latest-build/`. It preserves other files there, including saves. Ordinary analysis and regression runs leave this directory alone. The playable version now uses the integrated event table and relocated font.

Keep the ROM and patch private. Only the local builder and tests belong in the repository.
