# The forest item and the native event lookup

[Compare the captures](../work/juniper-drop/index.html) · [Verified measurements](../work/juniper-drop/results.json) · [Timing controls](../work/pilot-miss/report.json) · [Receipt checks](../tools/juniper_drop.py)

The first 8 MiB test of Rowan can produce a Faerie Stone on Julian’s reproducible controller route. The standard 4 MiB run does not. The same difference occurs before any council text or MP changes. An 8 MiB copy with the old event reader and mirrored game content follows the standard outcome.

At frame 12,860 the expanded run has already left the loop at C6:09AD waiting on the sound processor port. The standard run is still there. The [standard](../work/juniperqa/34d07bcb/clock/4/clock.tsv) and [expanded](../work/juniperqa/34d07bcb/clock/8/clock.tsv) interrupt traces show the difference. At the item check on frame 13,010 the random indices are 034F and 0350. The extra item produces an extra window and the return to the field moves from 13,108 to 13,136. The check observes the existing random sequence, award and inventory insertion. No random value is forced.

The separate AlignMiss option in [the event selector](../asm/event_direct.asm) adds two NOPs only when the native script is retained. It reproduces all 277 recorded battle samples on this route, including the return to the original random sequence. Six additional event checks cover 94 pages including protected equipment, a full inventory and a capped stack. Timing equivalence is specific to the tested cases. Earlier combat captures can differ by a moving sprite pose. The verifier compares the full 45-frame sample set from the final attack through the reward, and also compares captured sprite buffers on the alternate awards.

## English receipt

The unadjusted expanded route provides a natural slot 05 award. The [trial hook](../asm/juniper_drop.asm) checks the original five-cell item message before copying the second line from the expanded bank. Steam system 339 and item 05 yield “You receive” and “Faerie Stone!” The full item name fits in 71 of 80 pixels. Frame 13,010 credits one stone. The message returns on 13,014. The only changed pixels in the final sequence fall inside the receipt on samples 13,024, 13,032 and 13,040. Both runs return to the field on 13,136.

Three assisted controls substitute a different candidate after the natural roll. Fish Scale, Dragon Scale and an unrelated item each retain all 45 sampled frames and both sprite buffers. The receipt experiment and the timing adjustment are independent. The hardware comparison uses the timing adjustment alone.
