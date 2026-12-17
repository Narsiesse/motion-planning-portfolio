# Sequence — Design: frame stacking over the residual stream

This folder contains the design for Sequence: accumulating the ground-residual points from a window of consecutive frames, with ego-motion compensation, into one pooled cloud that is clustered and graded once \u2014 accumulate first, decide second.

The design states the weakness it addresses, how the mechanism differs from per-frame persistence voting, what a run would require, the pre-registered predictions, and the kill criteria. It contains no build and no run result.

Record: `bib-sequence-design-note.md`.
