# The gate post on his tape

The verification he ordered when the measure came in (Nov 14, 00:04):
does the real gate post affect the exit of a combo? Run it. If it is
not OK, fine-tune the turn or the knobs.

## The coarse/fine solve in this build — the driver's note (Nov 14)

This build ran at two resolutions, and the split was deliberate.
Across the open yard the exit was planned and judged on the yard's
1 m grid — coarse resolution, and the right one where clearances
are measured in metres. At the gate the solve changed resolution:
the standard line's win was 4.1 cm (worst corner 6.959 m against
the 7.0 m driveway line) and the trailer's margin past the post
was +0.04 m — centimetres, which a 1 m grid cannot even draw. The
grid was also caught lying at the tight spot: the raster fence
band reached 1.18 m into the corridor it borders. So at the gate
the raster was set aside and the rig was judged in continuous
geometry against the tape.

Why the tape exists — his words, Nov 14: "I measured a small area
relative to the whole yard for accuracy, for a fine detail — to
know where the post was, so it wouldn't be hit." Coarse on the
drive up to the post; fine at the gate, to make it possible to
pass through without hitting anything.

The lesson this is an instance of (Days 12–13 of the sprint):
spend resolution only where the clearance demands it — and finer
than your data is fake precision. The fine judgement at the gate
was possible because the measurement behind it was real.

## Defence Q&A

**Q1. What did the tape replace?**
A modelled disc — radius 0.30 m on the median centreline, placed off an estimated 6 ft from the gate. The tape gives the post's real faces and length: exit side 4.55 m of passage, entry side 5.67 m, and 4.54 m from the closed gate to the post's furthest-in part.

**Q2. What is the verdict on the exit?**
Not affected. Both exit lines clear the tape post's north face by about a metre — trailer +1.01 m on the wide line, +1.02 m on the standard line. No fine-tune was needed.

**Q3. Why couldn't the tape post just be drawn into the model's gate?**
Because the model's gate is compressed: its two lanes sit 4.49 m apart inside an 8.2 m corridor, while the tape's two passages alone total 10.22 m, before the post itself. Anchoring the tape to the model's corridor edges produced a rectangle every rig "hit" — a frame error, caught because the old disc scores reproduced exactly (-0.10 exit, -0.94 entry) while the rectangle said everything touched. Each lane was judged against its own taped passage instead.

**Q4. And the entry?**
The tractor clears the south face (+0.77 m). The trailer reads 0.00 at one pose of the turn-in — against a face placed by the centred-in-passage assumption, inside a gate cross-section the tape has shown is compressed. The old disc finding (-0.94 m) is dead. The honest last word on the entry trailer needs the gate station rebuilt to tape — a map decision, not a knob.

**Q5. What is the portfolio point?**
Ground truth replaced a guessed obstacle, the verification ran, one wrong method was caught and kept on the record, and the answer separated what the tape settles (the exit) from what it cannot settle inside a compressed model (the entry's last centimetres). The model's job is to catch up to the real yard.
