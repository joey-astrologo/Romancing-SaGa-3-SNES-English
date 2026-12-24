# Two replies after winning the battle

[View the paired screenshots](../work/post-combat-review.html) · [Mesen fixture](../tests/mesen/post-combat.lua) · [Verifier](../tools/post_combat.py)

Katarina defeated Gwayne and the Abyssal Naga in each of three builds. Controller input selected Doppelslasher during combat. The fixture gave her stronger stats, equipment and a skill before the encounter. The game set the battle result and chose the continuation branch in all eight runs, including two losses with her initial stats and gear.

| Scene | Boss HP after each damage step | Steam line | Pause | Close |
| --- | --- | ---: | ---: | ---: |
| Gwayne, 6E6 | 16,000 → 13,619 → 6,579 → 822 → 0 | 39447 | 11541 | 11682 |
| Abyssal Naga, A16 | 16,999 → 11,754 → 6,125 → 194 → 0 | 31616 | 12727 | 12778 |

The six assisted victories used Japanese Rev 1, Plus `cc4235c4…`, and the expanded preview `a0c31d71…`. Each pair matched the Japanese action, enemy HP, player HP and WP logs. The battle command screenshot also matched. Its Japanese equipment and technique labels remain translation work.

The English Gwayne reply contains 1,179 white pixels at (16, 15). The [rooftop fall](original-map.md) showed all 236 English pixels at (52, 107) on Plus and (48, 111) on the expanded preview. The verifier locates the moving text independently. Both replies begin their pauses and close on the Japanese frames.

## Fixture and limits

The [observer](../tests/mesen/post-combat.lua) replaces interaction 406 with event 6E6 or A14. Gwayne uses the castle room backdrop. A14 takes the original rooftop entrance from map 1BF and calls A16. The fixture supplies that entrance pointer. These sessions skip normal travel and party progression.

Before command `19 1A` or `19 47` executes, a temporary solo setup gives Katarina 999 HP, 99 WP, sword level 50, stat bytes at `F01E` and `F020` of 25 for Gwayne or 30 for the Naga, and skill `1B`. The setup equips Dragon Scale Blade, Willguard, Padded Gi, Power Gloves, Royal Ring and either Dragon Scale Coat or Archfiend’s Armor. These are controlled test values. Ordinary access to the resulting character build has not been established.

After the encounter starts, the fixture rejects further setup writes. It uses Down and A to select and confirm the attack. The game controls skills, damage, turns, enemy actions and outcomes. The verifier checks the setup log, initial boss health, HP progression, slot, script dispatches, both pause types, all English tile patterns and the visible text in both languages.

The two starting-gear Plus controls repeatedly press A for basic attacks. Gwayne retains 15,998 HP and the Naga 16,992 HP when Katarina falls. The result byte `F4A3` is `10` at return and at `FC:C807`. The game then runs `4F 0B` and stops the event. In every victory the same byte is `02` at both points, and the interpreter skips `4F 0B` and reaches the reply. The other room-based [after-call checks](after-call-routes.md) still use a supplied continuation flag.

## Reproduce

Use the [preview prerequisites](preview-plus.md). The replay builds both previews in memory, runs two Mesen sessions at a time, and prints its capture directory. It writes a gallery and a local JSON report. The playable builds and user saves stay unchanged.

```sh
python3 -m unittest discover -s tests -p test_post_combat.py
python3 -m tools.post_combat
```

For an offline check, supply the printed directory to `python3 -m tools.post_combat --recheck`.
