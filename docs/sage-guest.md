# Overnight at Castle Leonid

[Combined comparison](../work/sage/aligned/guest/index.html) · [Isolated scene](../work/sage-guest/fixed/index.html) · [Short names before and after the fix](../work/sage-guest/fixed/index.html#fix)

Event 4DD follows the two [guest-room greetings](thyme-castle.md). Both routes enter the same bedroom. The first three English pages remain unchanged. Five more Steam records supply seven screens. The comparison covers all ten screens. Monika introduces herself on a timer. The other nine wait for A.

## Reading and names

| Steam | Screen | Live reference |
|---|---|---|
| 45974 | Monika introduces herself | Monika with a final period |
| 45990 | The party asks what is wrong | Steam says “Milady” where Japanese used Monika's name |
| 46000 | Monika gives her reason and asks to stay | Two screens |
| 46010 | The party asks if Monika is frightened | “Lady” followed by five clear pixels, the current name and a comma |
| 46020 | Julian and a companion offer to stand guard | Julian’s live name and a separate screen for the reassurance |

The verifier reconstructs the words and punctuation from the English rows, then compares them to the local Steam database. It checks the emulator pixels against the Bold font, including previous lines retained when text scrolls. The room allows 144 pixels of ink. The first unchanged line measures 138 pixels, while the longest new line measures 128.

The source event in Thyme starts at `42:7796`. The translated event spans `53:8700` to the exclusive limit `53:89A5`. At depth two, the verifier checks the name bytes, length, bank, return address and script limit. Default Monika returns to `53:87FF` and `53:88F1`. Julian returns to `53:893F`. Edited Monika follows the alternative cursor at `53:88FC` after “Lady”. A one- or two-letter edit uses two transfers at `53:8904` and `53:8906` to include the comma.

## Replay scope

The full Snes9x run starts from power-on, uses FF SRAM, enters Luna for Thomas and takes the right staircase after Leonid’s audience. The replay keeps the kitchen inputs through frame 75,175 and the recorded guest approach through 76,551. Afterward, discrete three-frame A taps allow all lines to finish. The last tap is 120 frames later than in Thyme’s earlier greeting-only test. Both compared games use this same schedule.

| Controller frame | Matched result |
|---|---|
| 76,521 | Enter 4DD from the Thomas branch |
| 76,673 | Change from guest hall 225 to bedroom 221 |
| 77,224 · 77,254 · 77,554 | Advance the existing three speeches |
| 77,697 | Capture Monika’s timed introduction |
| 77,854 · 77,914 · 77,974 · 78,034 · 78,154 · 78,214 | Advance the remaining six pages |
| 78,235 | Return to 225 |
| 79,277 | Return to hall 220 |
| 79,640 · 79,647 | Reach 4DF and 4E1 |
| 80,100 | Finish after Leonid’s cave directions |

The 132-frame hold starts at 77,578 in Thyme and 77,576 in Sage on the ordinary walk. The line finishes drawing two ticks sooner. Both recordings accept all nine manual advances and leave each wait two ticks after the press begins. The slower test reloads each build’s own checkpoint from 75,176 and allows 90 extra ticks per press. It reaches the same destination at 80,910. At every recorded tick from 75,176, the verifier compares event, map, player coordinates, active flag, sampled random cursor, play clock and party data including funds.

Nine additional cases use a temporary fixture on the same approach. At 76,369 they change party order and the live name. The Monika cases also select role C. The fixture keeps these changes through 4DD and restores them after the script closes. The original actors and movement still belong to Thomas’s route. These are assisted checks, so they cannot establish a full controller route for the other protagonists.

- Monika reaches 4DD through 4DB, including both greeting wordings. Her tested spellings are the default, I, W, Li, Mia, Luna and eight Ws. The eight-letter case retains the four extra ticks on the last 4DB advance.
- Julian receives W and eight Ws on the original Thomas branch. These two swaps test his live reference in the guard speech.
- Each edited name gets a paired Thyme recording. The pixels and return addresses prove that the game reads the chosen name. The companion selections in the 4DB tests exercise Julian, Sarah, Ellen and Thomas.

## Punctuation checks

The first implementation `7dfe3a29` drew the correct “Lady W,” and “Lady Li,” but left 30 and 33 extra white pixels after the commas respectively. The second transfer had changed the letter index in Y. The corrected punctuation path preserves Y. The test retains both failed captures and requires the pixel comparison to reject them. No manual image corrections are used.

The first combined image `e79bd619` cleared the bedroom checks, but the additional punctuation lookup also affected Sarah’s earlier route. The retimed selector at `54:2380` directs only depth-two 4DD calls to the bedroom code. Event 856 continues to the existing checks at `EF:87CA`. Other calls return to the original reader through a NOP that preserves the expected timing. The script, masks, and bedroom routine are unchanged. The bedroom recordings cover these guest calls. Sarah’s route has a separate regression check.

The [first retiming](../work/sage/timed/guest/index.html) matched all 187 pictures from the earlier combined run. The walk, slow read and default Monika traces match in full. In eight edited-name cases, the only differing trace field is the full WRAM hash. The first such difference follows a name read. Among the saved WRAM snapshots, differences occur only in the stack area at `$1F77–1F7A` at frame 78,454 for I, eight Ws and Luna. The other sampled fields and all screen timings match.

A later inn timing check uncovered a delay on an unrelated return through the ferry reader. The aligned version tests for 4DD immediately after the depth-two check and retains the original ferry fallback. It preserves the earlier punctuation selector, dialogue script, name masks and bedroom routine.

The aligned run matched all 187 pictures, controller inputs, live substitutions and screen timings from the previous retiming. The full WRAM hash differs on 816 frames of the controller walk, first at 77,574 as the name returns. That hash is also the sole differing trace column across the ten other cases. Out of 55 full WRAM snapshots, eight post-scene snapshots differ exclusively at stack addresses `$1F77–1F7A`. No saved party, inventory, money or position values changed.

## Reproduction

The controls use aligned Thyme `e0aae4a2`. The aligned story build is `374e849f`, with combined candidate `ab79bde1`. The earlier retimed story build is `f1bfba9f`, with combined candidate `b4da37d7`. The earlier standalone build `0df2ebda` and [first combined test](../work/sage/combined/guest/index.html) use `story.build(base,timed=False)` and `story.event(base,timed=False)` for the bedroom overlay. The aligned controller trace has SHA-256 `79757b88e24fa56ff4fedc1040dac940b42f4e5792145835092a1528f8192acb`. The earlier controller traces have SHA-256 `3b95d35055f948ed59430895e04338cd57c10db14b69e97c3659fec80668b3c9`. The tests use the private recordings when present.

```python
from tools import sage, sage_bedroom as story, sage_guest as guest
base=story.t.read(story.t.ALIGNED)
info=story.event(base)
image=sage.read()
path=sage.FINAL/'guest'
print(guest.verify(path,image,info))
print(guest.gallery(path))
print(guest.negative())
```

For a new recording choose an empty directory and run `guest.record(path,image)` before verification. Use `story.aligned(base)` for the aligned story, `story.build(base)` for the first retiming, or `base` to generate a fresh reference set. Pass a new reference directory as `controls=` to both verification and gallery functions when replacing the default reference location. Run `python3 -B -m unittest tests.test_sage_guest` for the focused suite.
