# Winning with a full wallet

The [wallet fixture](../tests/mesen/wallet_rowan.lua) starts from the existing assisted Abyssal Naga checkpoint just before victory on the rooftop. Both cartridges load the same state at frame 12404. The game computes 76 aurums. At C2:E1A2 the fixture records all 128 KiB of work RAM, changes only the starting wallet at 7E:F31A when needed, and records work RAM again. The zero case also clears the pending award at 7E:1487. No case writes the displayed digits or the bank. This approach exercises the actual payment decision, which took place before the earlier [digit width tests](reward-aspen.md).

## Cartridge logic

* C2:E1A2 reads the award. A zero result returns directly at C2:E1D4 without formatting a number or opening a payment window.
* C2:E1B2 adds the wallet and award. C2:E1BA compares the result with `2710` hex, or 10,000. Both equality and smaller totals reach C2:E1CE, which stores the sum and calls C2:CF11. This is the [ordinary compact English payment](reward-aspen.md).
* A larger total takes C2:E1C3, stores 10,000 and calls C2:CF70. C2:CFAA and C2:CFBD draw separate message lines. The decimal formatter receives the offered amount, so the number can exceed the actual increase.

Both overflow strings remain in Japanese. FD:9AB0 contains オーラムを手に入れたが and FD:9ABD contains 持ち切れなかった. Steam system message 341 gives “You receive {A_GAINED} aurums, but could not carry all of them.” The second Japanese line uses 切 on the SFC and き in the Steam source. A later translation should preserve the distinction between the amount offered and the amount that fits. This regression changes no game code.

## Comparison on Alder and Hazel

[Full trace report](../work/wallet-rowan/paired/report.json) · [Verifier](../tools/wallet_rowan.py) · [Tests](../tests/test_wallet_rowan.py)

| Starting wallet | Offered | Kept | Final wallet | Hazel capture |
| ---: | ---: | ---: | ---: | --- |
| 100 | 76 | 76 | 176 | [Ordinary](../work/wallet-rowan/paired/trial/ordinary/12455.png) |
| 9,923 | 76 | 76 | 9,999 | [Below the cap](../work/wallet-rowan/paired/trial/below/12455.png) |
| 9,924 | 76 | 76 | 10,000 | [Exactly full](../work/wallet-rowan/paired/trial/exact/12455.png) |
| 9,925 | 76 | 75 | 10,000 | [One lost](../work/wallet-rowan/paired/trial/over/12455.png) |
| 9,999 | 76 | 1 | 10,000 | [One kept](../work/wallet-rowan/paired/trial/one-left/12455.png) |
| 10,000 | 76 | 0 | 10,000 | [Already full](../work/wallet-rowan/paired/trial/full/12455.png) |
| 10,000 | 0 | 0 | 10,000 | [No payment](../work/wallet-rowan/paired/trial/zero/12440.png) |

All seven pairs agreed. The bank words at 7E:F31C and F31E remained zero. After the WP increase at 12412–12413, the payment check ran at 12432. The ordinary 76 message drew at 12439–12441. The overflow rows drew at 12439–12442 and 12442–12443. Both paths returned at frame 12461. The zero case returned immediately at frame 12432.

The verifier compares the full hook and frame log through 12480, including CPU registers and master clocks. It checks work RAM before and after the intervention and on return, plus work RAM and video RAM at four frames. It checks the WP and ordinary payment graphics using their existing Bold verifiers. Each overflow draw is checked against the original 2,048-byte staging buffer, the upload at VRAM byte 4800 and the foreground and outline pixels on the screen. The overflow and ordinary panels are captured at 12455. In the preliminary zero case the map was already fading at that frame and two screenshot samples differed while video RAM matched. The paired zero captures use 12440, before the fade, with unchanged payment memory.

Only the usual payment of 76 and the forced zero exit are covered here. The [next study](wallet-english.md) exercises additional award amounts before formatting.

## Reproduction

The control is Alder (`feeed773…`), the comparison is Hazel (`7f851916…`) and the shared checkpoint comes from the Spruce side of the Alder payment tests. Its SHA-256 is `d9887fd65a689cb977affc02daa7ba839d519d731dfda16e65e204185e031da3`. The automated comparison runs serially. Use a fresh output path for new captures.

```sh
python3 -B -m unittest tests.test_wallet_rowan
python3 -B -m tools.wallet_rowan --recheck work/wallet-rowan/paired
python3 -B -m tools.wallet_rowan --capture work/wallet-rowan/replay
```

To recreate the checkpoint in a fresh project checkout, use `post_combat.replay(root, spruce_build.build(), "A16", "menus", wrapper=regression.TEST/"reward_aspen.lua")` with the modules from `tools` and an empty absolute directory as `root`. Pass the resulting `root/"menusA16/amount.mss"` to `wallet_rowan.replay` as the checkpoint argument.
