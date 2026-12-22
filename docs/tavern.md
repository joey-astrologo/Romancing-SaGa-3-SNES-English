# One tavern exchange across six routes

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
