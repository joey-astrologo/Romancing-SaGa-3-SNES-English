# Rumors about the Abyss Gates

[Paired screenshots](../work/yew-rumors/paired/index.html) · [Evidence](../work/yew-rumors/paired/results.json) · [Compiler](../tools/yew_rumors.py) · [Tests](../tests/test_yew_rumors.py)

Steam record 60795 has two versions of the same thought. The compiler rebuilds each Japanese branch, including the shared middle clause, before taking its corresponding English words. Julian gets three reading stops. Ellen, Sarah and Monika each get four. Every line fits eight 16-pixel cells. A ninth cell can scroll the oldest line away. The test reads all three visible rows after each pause, including the empty rows on the women's first page.

The native 84F check for Khalid still jumps to 851. The other four heroes go through the original gender decision. They enter 850 for the second half and return to the closing decision. Both English endings have the same words. The new handler for 850 selects the original Japanese middle clause for Khalid. Two empty native commands there preserve the campaign's timing. The separate translation of 851 needs a live monster lookup.

Only two directory entries change. The script starts at 53:5000 and 53:5400. The exclusive limits are 53:5150 and 53:5494. A delimiter immediately after each run prevents the reader from treating unused storage as a continuation. The first test without this delimiter ran into the next bytes on Ellen's route. The bitmap records 89 block starts in 54:0A00–0AFF.

| Protagonist | Entered name | Yew exit | Trial exit | Party states in order |
|---|---|---:|---:|---:|
| Julian | Default | 25,171 | 25,261 | 38 |
| Ellen | Luna | 26,281 | 26,401 | 80 |
| Sarah | Luna | 25,231 | 25,351 | 80 |
| Monika | Luna | 28,171 | 28,291 | 80 |
| Khalid | Default | 22,921 | 22,921 | 32 |

These playthroughs give the text time to settle for screenshots. For everyone except Khalid the driver withholds advance during the first 15 frames at each stop. The numbers are replay frames, not mandatory reading times. In the separate ordinary-input test Julian and Khalid both regain the original schedule before camp. Ordered comparisons drop repeated states and the four play-clock bytes. They include the inventory, all transient changes, the event chain and random cursor. One later background sprite differs for Ellen and Monika. On Khalid's first page only the right edge beyond the bubble differs.

The follow-up campaign changes just 52 script addresses and limits in the trace. Both battles match through 18,347 memory samples and all 16 pictures. This isolated trial has SHA-256 `fa70cb2167cc15701b410a862de73318e36ae91c9d28d38fee4334fbdce96012`.

```sh
python3 -B -m tools.yew_rumors --recheck work/yew-rumors/paired
python3 -B -m tools.yew_rumors --capture work/yew-rumors/repeat
python3 -B -m unittest tests.test_yew_rumors
```
