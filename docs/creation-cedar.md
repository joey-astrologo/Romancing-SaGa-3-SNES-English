# Default names on the keyboard

Cedar shows all eight English defaults as soon as the keyboard opens. **Press Start to keep the default.** To enter another name, move down to the letters and use B until every original character is gone. The game still rejects typing an English letter while any Japanese name bytes remain. The blue letter previews the current key.

**A partial deletion shows the remaining Japanese characters.** The Japanese default is still the saved name. Each press of B removes one of its original characters. Displaying a shortened English alias after a deletion could misrepresent the actual saved name. For example, Sarah occupies two Japanese slots. One B leaves サ and the next clears the field. The eight-letter English limit, automatic capitalization and save format stay as before.

## Graphics

The [builder](../tools/creation_cedar.py) changes the initial tile number at `C5:8B87` from `03DE` to `03CE`. The earlier [Grove transfer](creation-grove.md) already loads both the proportional Bold name and the original characters. The builder checks that all eight English names fit their original cell counts. Sarah uses 29 of 32 pixels, the tightest fit.

The [B handler](../asm/creation_cedar.asm) at `E6:ED08–ED54` replaces the queue reset at `C5:8ED3`. When deleting from a Japanese default it queues the surviving original characters before the native cursor update. It leaves the actual deletion, the length and the typing checks to the game. Four delay iterations preserve Julian's observed Snes9x encounter after entering ABC.

Uppercase M and W were the only high-resolution letters that touched both boundaries of their 16-pixel cells. The original double-width masks contained two copies of each edge column. The builder removes only the outer copy on each side, leaving a two-pixel gap between adjacent capitals. It verifies the complete original 2,048-byte atlas at `C6:9A00` before replacing it. This affects the keyboard, fixed-width player names, party menus and save slots. The proportional dialogue font, battle graphics and every other glyph stay unchanged.

## Reproduction

Run `python3 -B -m unittest discover -s tests -p test_creation_cedar.py` for offline checks. With local sources, WLA-DX, Mesen and Snes9x available, `python3 -B -m tools.creation_cedar` builds a separate trial on Grove and prints the capture directory. The isolated cartridge SHA-256 is `d741990c4447adb4b89384423ccf2d5fbc3ea89d99e337f49bec5f299f0b35ef`. A combined preview calls `replay(root,base,image)` and `verify(root,base,image)`. The control restores the four Cedar spans and retains Grove's setup.

- The [Mesen keyboard capture](../tests/mesen/creation_cedar.lua) checks the displayed defaults, actor, original length and all eight name bytes. It also checks all 20 Grove setup pages, the 21-screen controller loop, all eight Snes9x seeds, the confirmation profiles and returning to the roster. Character portraits must match a recorded pose of the correct actor.
- The [edit replay](../tests/mesen/creation_cedar_edit.lua) checks 15 screens as Julian attempts to mix alphabets, erases four kana and types and deletes M. In `trial/edit`, compare `620.png`, `650.png`, `770.png` and `950.png`. The separate Sarah replay checks eight W letters in the keyboard, setup pages, confirmation and proportional dialogue. See `trial/wide/1100.png`, `trial/wide/stars.png`, `trial/wide/1370.png` and `trial/wide/2330.png`.
- The [Snes9x worker](../tools/creation_cedar_save.py) enters MM as Katarina, opens the party menu, writes slot one and restores it in a fresh process. It compares five name fields, the rest of each screen, the player samples and the full save bytes. See `trial/save/menu.png`, `trial/save/saved.png` and `trial/load/load.png`.
- The standalone run additionally checks the tavern, Khalid's forest exit and the first encounter after entering ABC. These checks cover the specified inputs and emulator versions. Physical hardware and other input timings remain unverified.
