# The Sinon tavern across six routes

[View 19 original screenshots with Steam captions](../work/sinon.html) · [Play the four-event pilot](playtest.md)

The Japanese event `84A` starts when the party arrives. It ends when Sarah or Thomas takes the kitchen branch to `84B`, or when Julian and Ellen finish talking and continue to `84C`. The gallery includes the first kitchen frame to show the handoff. The playable pilot translates [the greeting and Julian’s weather report](arrival.md), [Julian’s request and Thomas’s reply](exchange.md), [the kitchen invitation](kitchen.md), [the news about the ship](ship.md) and [the final five pages](tavern-end.md). Japanese resumes in the next event on both branches.

## Full event map

```sh
python3 -m tools.build
python3 -m tools.review --event 84A --instructions
python3 -m tools.sinon_check --jobs 6
```

The [reader and writer](../tools/sinon.py) rebuild 94 instructions covering all 567 bytes and the two cumulative pointer words. Fourteen text fragments occupy 337 bytes. Together they correspond to 12 Steam records, including the separate pause at 59701. The listing gives file offsets. The table below uses CPU addresses in bank FC, inclusive.

| Range | Steam lines | What happens |
|---|---|---|
| 192C–1951 | 59681 | The innkeeper greets Julian. The English greeting measures 124 pixels in Bold in a 144-pixel text area. |
| 1952–199C | 59695, 59701 | Ellen, Thomas and Sarah enter. Julian comments on the rain. Wait `2B 08` precedes the input pause. |
| 199D–19E4 | 59720, 59783 | Julian asks Thomas to speak with Ellen. Two possible openings join a shared ending. Thomas answers in a second window. |
| 19E5–1A31 | 59793, 59803 | Thomas calls Sarah by name. Three actors turn between the name and the invitation. Two pauses share a window. |
| 1A32–1A6C | 59818 | Thomas addresses the innkeeper. His window follows him during movement with no button pause. |
| 1A6D–1A76 | 59832, 59834 | Sarah and Thomas each have a conditional transfer to the kitchen. |
| 1A77–1AA2 | 59844 | Julian names Ellen, Yarmouth and Myules. Two place commands use the same temporary RAM buffer as the character names. |
| 1AA3–1ABA | 59864 | Ellen answers above Julian’s window. |
| 1ABB–1AED | 59872 | The game returns to Julian’s window and scrolls his invitation. |
| 1AEE–1B62 | 59891 | Ellen’s larger window opens. Both windows close before the transfer to `84C`. |

The original stores place commands as `3B` and the slot number. The generic matcher cannot establish all these links. In particular its four-byte hit for line 70160 is inside Julian’s invitation. The complete instruction listing and route traces resolve that fragment to 59872. The general candidate counts stay unchanged.

### Differences to preserve during translation

- At 59872 the SFC inserts Loanne with `3B 08` and pauses twice. Steam’s English drops the place and pauses three times. Its Japanese has a leading newline that the SFC omits when switching back to the lower window.
- At 59891 the SFC inserts Julian’s name with `4A 00`. Steam’s English omits the address. Its Japanese has an extra line break where the SFC wraps automatically. Keep the live name and review the English sentence in context.
- The local decoder reads `22 D8` as 港 and `22 D6` as 頃. The Japanese game reuses the glyphs for ベ in 食べる and ー in 一緒. These allowances apply only to the reviewed text. They do not change the general character table.

### Evidence from Mesen

The [paired replay](../tools/sinon_check.py) runs Japanese Rev 1 and the three-event Bold pilot from the same power-on fixture. It checks 74 windows per image, including one moving window on every route. Each capture occurs six frames after a pause or the kitchen wait. The moving window’s left edge ranges from x=81 to 85 in the observed frames. The check bounds that position and aligns the complete white text and yellow outline mask. All other masks retain absolute coordinates.

The [observer](../tests/mesen/sinon.lua) records dispatch addresses, name sources, substituted bytes, window selection, dimensions, cursor and tile map. Every decoded instruction runs on at least one route. Julian, Sarah, Ellen and Thomas enter after two extra reading pauses in the translated opening. Their arrival offsets of 121 or 119 frames settle to 120 at the first close. Khalid and Monika keep the original timing. The run directory contains a report and each replay’s raw evidence under `sinon/`. This checks the Japanese tavern on both cartridges. The [English replay suite](tavern-end.md) covers the later windows. The rest of the kitchen event and hardware testing remain open.

## Julian’s request

**Translation decision.** Julian asks Thomas for a moment to speak with Ellen. Five remaster routes use “Tom” at the start. Thomas’s route substitutes his chosen name. All six use the name command for Ellen. One English sentence can serve all six routes if it preserves both name decisions. Thomas’s reply can use the same wording on every route. The next conversation still depends on the protagonist.

## Inspect the evidence

```sh
python3 -m tools.build
python3 -m tools.review --line 59720
python3 -m tools.review --line 59783
python3 -m tools.regression --dialogue --jobs 3
```

The six `mesen-tavern-*` folders contain a trace and three frames each. Open `request.png`, `answer.png` and `follow.png` in that order. The [gallery](regression.md#local-gallery) shows one frame from each route. The [Lua driver](../tests/mesen/opening.lua) uses controller input from the shared reset fixture with no event substitution. Thomas and Ellen each get an eight-character name through the naming menu. The other four runs keep the default names.

## Who speaks and where the routes go

The remaster directs Julian to speak at line 59710, tests Thomas’s flag at 59712 and begins the alternative text at 59720. It assigns the reply to Thomas at 59782, with text at 59783. The Japanese screen shows both windows together when Thomas answers. The lower tail points to Julian, the upper one to Thomas. The comparison retains both outlines.

The SFC selector at `C0:1B4C` receives event `84A` from two different callers. Its range is `FC:192C–1B62` inclusive on Japanese Rev 1. The caller column gives the event and operand address at selection. The next event column shows the first transfer out of `84A`. On four routes Julian speaks to Ellen before transferring to `84C`. Sarah and Thomas instead enter `84B` for the kitchen conversation.

| Protagonist | Actor ID | Caller | 7E:F483 | How Julian addresses Thomas | Ellen’s name | Next event and operand |
|---|---|---|---|---|---|---|
| Julian | 00 | 849 at FC:192A | AA | Tom | Table | 84C at FC:1B61 |
| Khalid | 04 | 847 at FC:1834 | AA | Tom | Table | 84C at FC:1B61 |
| Monika | 06 | 849 at FC:192A | AA | Tom | Table | 84C at FC:1B61 |
| Ellen | 01 | 849 at FC:192A | AA | Tom | Player | 84C at FC:1B61 |
| Sarah | 02 | 849 at FC:192A | CA | Tom | Table | 84B at FC:1A70 |
| Thomas | 03 | 849 at FC:192A | AC | Player name | Table | 84B at FC:1A75 |

Sarah and Julian have identical text and window outlines for the request and answer. Their follow-up screens differ. The branch at `FC:1A6D` checks Sarah first. A match transfers immediately. Otherwise `FC:1A72` checks Thomas. The remaster has the corresponding tests at 59832 and 59834. Keeping the text and the next event as separate checks catches a correct-looking line followed by the wrong scene.

## How the same line is stored

In the remaster, the two language columns wrap independently, so a single row can belong to different route tags in Japanese and English. The [reader](../tools/tavern.py) parses each column separately, pairs the alternatives by tag and preserves the final pause. The remaster spells Monika’s tag `*monica`. The parser rejects missing, repeated, nested or unclosed alternatives and changed name variables. It applies only to the reviewed block at 59720.

| SFC file offset | Meaning |
|---|---|
| 3C19A7 and 3C19AB | Window position and tail commands before Julian’s request |
| 3C19AF | Branch on flag 33. Thomas reads 3C19B2 and the others read 3C19B4. |
| 3C19B6 | Thomas reads `4A 03`, then skips the literal nickname via 3C19B8. |
| 3C19BA | Other routes read `95 A2`, the two kana in トム. |
| 3C19BC–3C19CC | Shared 17-byte ending, including the name command `4A 01` at 3C19BE, two line breaks and a pause |
| 3C19D6–3C19D8 | `4B 04 29` precedes Thomas’s speech window |
| 3C19D9–3C19E2 | Thomas’s reply, including the pause |
| 3C19E3 and 3C19E4 | Close both windows |

The script reader temporarily fetches name bytes from `7E:D56D`. Tests check the source, each name byte and the return to the script. They also check the dispatch order, actor ID, event boundaries and flags. Each screenshot is taken eight frames after its pause is read and before the next command. The Japanese rebuild re-encodes both two-byte beginnings and the shared 17-byte ending, adding 21 distinct bytes. It leaves branch instructions in place.

The private `route_dialogue` table stores the six pairs and their paths. The generic contiguous matcher still classifies the original unsplit block as `unsupported_control`. This avoids counting six versions of one shared fragment as six new contiguous matches. The generic match for the reply remains a separate record.

## A case where copying one English string would lose a choice

```sh
python3 -m tools.review --repeated 'この町キライ'
python3 -m tools.review --line 46847
python3 -m tools.review --line 46883
```

Tatyana speaks the same Japanese sentence at both entrances to Ryblov. The remaster comments identify the east entrance at 46827 and the west entrance at 46865. Its English text differs between 46847 and 46883. Both searches return SFC events `70E` and `70F`. Keep both candidates until a trace establishes the corresponding entrance for each SFC event.

Across the supplied remaster, 465 dialogue blocks form 183 groups of repeated displayed Japanese. Of those groups, 82 have more than one English rendering. The comparison uses exact displayed strings, including pauses, variable markers, punctuation and wrapping. It excludes choices, missing Japanese text and blocks without English prose. The 82 include formatting differences. They measure review work, not translation errors. The command shows all English alternatives in each matching group even if only one contains the search term.
