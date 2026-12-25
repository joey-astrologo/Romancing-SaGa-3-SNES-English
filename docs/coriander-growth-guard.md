# Growth panels outside the selected positions

[Growth layout comparison](coriander-growth.md) · [Dispatch code](../tools/coriander_growth_guard.py) · [Assisted probe](../tools/coriander_growth_probes.py)

The first growth overlay took a longer path for some unrelated combinations of growth type and panel position. The initial Thomas comparison did not exercise them. In a controlled matrix, the first version changed the CPU snapshot for 204 out of 450 unselected combinations. The corrected gate matches **every original state for all 450** in both layouts. The original and corrected translations also agree for all 18 selected combinations.

## How to interpret the matrix

The harness restores the same three Snes9x states from the Thomas control at 57,801, 61,101 and 104,675. Six ticks later it varies only the display selector, requested origin, actor pointer and cell count. For two sites it also updates the matching column and row saved by FE:A511, after checking those saved values. The third site is already past that restore. The game continues with the recorded controls. A later read confirms the selected actor, coordinates, selector and FD:9A5E system suffix.

Each layout uses six actor record addresses from 153D through 1588, six pairs of panel coordinates, all 11 weapon and magic school selectors and both points selectors. These are **assisted combinations**. They exercise the routing logic, including combinations that ordinary play might never request. They do not model acquiring an actual skill or test a graphic at a deliberately inconsistent origin. Ordinary combat proof uses the separate cold replays.

| Per layout | Count |
|---|---:|
| Assisted cases | 468 |
| Full post-dispatch Snes9x snapshots | 2,808 |
| Selected cases compared with earlier translated states | 18 |
| Unselected cases compared with the parent | 450 |
| Earlier unselected CPU differences | 1,206 |
| Earlier unselected work RAM differences | 702 |
| Remaining unselected state differences | 0 |

## Correction

Both entry points still select slot 11 hex. The first string has already established the source bank and system-string flag. The new dispatch compares the selector first, then checks the complete two-byte origin. It restores the original pointer and hidden high accumulator byte. Branch delays preserve the return time if any test fails. The new entry locations in bank 61 are E2E8, E3E2 and E509. The return addresses of the temporary native glyph calls remain identical to the first overlay. This also preserves the earlier temporary stack values and SP draw phase. Neither graphic option has changed.

The builder checks the setup, draw and lookup code and each expansion mirror before installation. The standalone comparisons use the corrected Coriander parent 26970de5. The updated wide trial begins a99e362c and the taller trial begins e270b1d3. The first overlays remain separately reproducible.

## Reproduction

With the local controller checkpoint evidence installed, use the following from the repository root.

```python
from tools import coriander_growth_probes as probes
for layout in 'AB':
    probes.record(probes.ROOT/layout, probes.g.parent(), layout)
    print(probes.standalone(layout))
```

Run `PYTHONPATH=. python3 -B -m unittest tests.test_coriander_growth_guard -v` for the independent cartridge guards, selector coverage and recorded-state checks. `tools.coriander_growth_guard` exposes the original layout API and keeps the existing cold route, frame and memory pins.
