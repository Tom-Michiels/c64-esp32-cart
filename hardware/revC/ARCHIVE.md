# Rev C archive

The rev C board as it was when verification stopped it: see `../VERIFICATION.md`.
**Do not order it.** Kept so that the benches can be pointed at it and shown
to fail:

- `netlist.py`, `cart.kicad_pcb`, `out/` : the design and its Gerbers
- `verify/tb.v`, `sim/tests.c`, `firmware/` : the rev C versions of the timing
  bench, the system tests and the bus driver (the protocol changed in rev D)
- `verify/revC_timing_result.txt`, `sim/revC_baseline_result.txt` : what they reported
