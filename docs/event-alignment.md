# Reviewing Japanese matches

[Search the additional leads](../work/event-alignment/index.html) · [Event archive](event-rebuild.md) · [Tests](../tests/test_event_alignment.py)

The [matcher](../tools/event_alignment.py) looks inside the reconstructed event instructions. It keeps the existing database and the ROM read-only. Run `python3 -B -m tools.event_alignment` to recreate the private [JSON](../work/event-alignment/leads.json) and gallery.

The new scan checks live place codes such as 3B 0B for Podorui. It never starts a match inside an operand, crosses an event boundary or treats the intervening bytes of a different command as text. It checks the ordered control bytes and their parameters. A separate search can ignore the position of explicit line breaks. Pauses still have to match. Unsupported controls are excluded. An alternate reading that has a different number of line breaks still counts when testing for a repeated source.

| Evidence | Leads | Review |
| --- | ---: | --- |
| Exact | 33 | The whole Japanese byte span re-encodes with known glyphs and controls. Check the speaker and scene before editing. |
| Corroborated glyphs | 17 | At least two distinct exact-layout messages suggest the same character for each unknown code. Check rendered Japanese. |
| Check glyphs | 55 | The substitution lacks sufficient independent evidence. |
| Check line breaks | 182 | Ignore newline commands to find the candidate. Check automatic wrapping, scrolling and any unconfirmed glyphs. |

These 287 leads exclude existing seed, unique and ambiguous matches. They include work already matched by hand, such as [Thomas’s reassurance](../work/event-alignment/index.html#L61252). The report counts evidence for a mapping exactly once. It does not count completed translations. New readings stay out of the production dictionary until checked. For example, [line 61516](../work/event-alignment/index.html#L61516) has a complete location match and [61531](../work/event-alignment/index.html#L61531) still needs a line-break check in event 858.
