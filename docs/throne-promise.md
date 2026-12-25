# Monika’s objection and Katarina’s promise

[Compare the Snes9x screens](../work/throne-promise/sample/index.html) · [Measurements](../work/throne-promise/sample/results.json) · [The terms of exile](throne-exile.md)

Steam 72831 maps to B67 at FC:D665–D672. Steam 72788 maps to B64 at FC:D5FD–D629. The verifier re-encodes each Japanese source, checks that its only match starts at the expected event and checks the English against Steam after reflow.

> Mikhail, does that punishment truly fit the crime!?
>
> Thank you, Milord.
>
> I will return with the Masquerade in hand.

Japanese uses the family title at slot FC. Steam explicitly calls for Mikhail by name, so B67 now uses character 05. His name and comma occupy the first row, with room for eight wide letters. The sword still comes from variable 10, set to item 34 hex by the preceding B62. The game draws “Masquerade in hand.” across the live mask boundary. Both word gaps measure five pixels.

## From the cell to the city

The new Katarina route starts Snes9x from power-on with blank SRAM and controller 1. There are no memory edits, save-state loads or branch overrides. It follows the existing wait route to the cell. Holding left on frames 11,001–11,016 and down on 11,017–11,124 triggers event 412 at 11,122. Event B59 begins at 11,824 with a return to FB:0E28. On this path, the party checks at the end of B59 lead directly to B66. The replay reaches B62, B63, B6B, B67, B64, B6C, B65 and B6D in order. It checks each English foreground from the haircut through the promise. The lower confession window remains open under Mikhail’s answer.

| Pause | Japanese cursor | Steam cursor | A press on both |
|---|---:|---:|---:|
| Monika’s objection | 17,099 | 17,107 | 17,130 |
| Katarina’s thanks | 17,154 | 17,145 | 17,160 |
| Her promise | 17,186 | 17,179 | 17,220 |

These are frames when the cursor first reaches a wait command. Drawing or scrolling can still be in progress. The main movie omits the automatic test taps at 17,100 and 17,190 on both images. B6C begins at 17,230. Event 496 ends at the same city position and returns to FB:0E28. All 18,070 event, map, position, activity, RNG, player name, party and controller samples agree. Full WRAM diverges when the game draws different dialogue. The 15 screenshots outside the changed exchange agree byte for byte. B6C, B65, B6D and the city warning are still in Japanese.

Khalid reaches a different farewell. That controller pair checks 24,851 field and 6,684 boss records plus 54 screenshots on the route to the street. Three **assisted** recordings change branch flags at the audience decision to test B60, nested B60 and B61. All three use the same checkpoints and controls as the [exile study](throne-exile.md) through the third advance. Each new recording covers 7,158 field samples and reaches B6C. A further 12 assisted replays temporarily set the active actor and player name during the Mikhail lookup. They cover I, W, Jo, WW, Luna and WWWWWWWW at both stack depths. The complete foreground, including the comma, is checked pixel by pixel. The original player returns as soon as the name lookup finishes.

## Early input

An additional single-frame A press on 17,190 advances the English version once. The game then waits on B6C at FC:D74D through frame 17,300. Japanese still waits at FC:D627 on B64. The two versions accept the same normal presses in the main movie.

Repeating A every 30 frames gives English an earlier entry to the next branch. The city warning at FB:3495 receives a separate advance on frame 18,030 instead of 18,060. Event 43D then starts on 18,049 instead of 18,079. The field and party states agree again by 18,162. Releasing A at 17,900 leaves both versions waiting at the warning until a single press on 18,150. Both enter 43D on 18,169. The earlier advance does not carry into the warning.

A separate diagnostic adds nine and seven skipped script commands to the two replies. Both B64 cursor times then match Japanese exactly, but the press on 17,190 still advances English. That test demonstrates why a matching wait cursor alone cannot prove the same input timing. The trial keeps the shorter drawing path. No timer or extra pause was added.

## Storage and replay

B67 occupies 53:77B0–77FA and B64 follows at 53:77FB–7848. The two sets of masks occupy 53:7900–79FF and 53:7E80–7FFF. A failed B6B comparison enters the new bank 53 reader at 7AC0. A failed B66 keyboard test in bank 55 enters the guard at 53:7B40. It checks the event, call depth, bank, saved script cursor and limit before using the earlier comma routine. The default masks additionally require the precise actor or item bytes. The 30 new markers fit in 54:0EF6–0F08. Mesen checks 3,072 directory slots and 229,379 dispatch samples. Banks 53 and 55 have 1,752 and 391 marked blocks.

Parent SHA-256 `dd2ff2161bd2ceb07aed1326966c865234e3b857593a3ff580bc17afe0d1603a`. Trial SHA-256 `31863dc9ca233a476e87731308b8a327a766bedac88596c78eb1375545b23e74`. The timing-only diagnostic is `ff528ef9ddb558d0c66e709c6b75fd36f8b309f89760b93a032c2c61a0bc784d`.

```sh
python3 -B -m unittest discover -s tests -p 'test_throne*.py'
python3 -B - <<'PY'
from tools import throne_promise as p
base = p.SOURCE.read_bytes()
image = p.build(base)
print(p.verify(p.ROOT / "sample", base, image)["katarina"])
PY
```

Fresh standalone evidence uses `p.record(root, base, image)` followed by `p.write(root, base, image)` in a new directory.

## Combined candidates

[Chestnut with the restored selector](../work/chestnut/joined/palace/restored/index.html) · [Guarded action panels](../work/chestnut/joined/palace/low4/index.html)

The combined checks remove only the B67 and B64 edits to create an exact sibling. The first pair uses `435fca6b531eb061feb479d579572d11a62b5f45798411222ae9b59897ed6d2a` with the restored Events selector. The second uses `dd163f14b39aa0ef7a5f94f5eafe887dac4467b85f3e55e501c60ce3e23f62c5` with guarded battle responses. Both pass the four dialogue comparisons, 12 assisted edits, Khalid’s control and the routing probes.

A separate regression compares the guarded response build directly against the first pair’s trial. This matters because two siblings can share the same earlier gameplay change. The initial battle response caused an RNG difference in the forest at 14,863. A second version passed the forest but changed flag B0 at 54,583 in Loanne. A later revision matched the outcomes but differed on 2,944 full-memory samples. The guarded version matches the entire recorded field, army and boss traces, 54 Khalid screenshots and the complete Katarina controller recording.

```sh
python3 -B -m unittest discover -s tests -p 'test_chestnut_promise.py'
python3 -B - <<'PY'
from tools import chestnut_promise as study
print(study.verify()["controller"])
print(study.verify(study.GUARD, candidate=study.GUARDED)["katarina"])
print(study.campaign())
PY
```
